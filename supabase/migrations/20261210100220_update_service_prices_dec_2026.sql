-- December 2026 price list (already applied on the live database).
-- Tanks 799/999/1299/1599/1999, solar panel 80 each, solar repair 799.
do $mig$
declare f text; d text; n text;
begin
  foreach f in array array['public.booking_price_floor(text)','public.booking_price_floor_for_user(text,uuid)'] loop
    d := pg_get_functiondef(f::regprocedure);
    n := replace(d, 'case m[1]::int when 500 then 1000 when 750 then 1500 when 1000 then 1800 when 1500 then 2000 when 2000 then 2500 end',
                    'case m[1]::int when 500 then 799 when 750 then 999 when 1000 then 1299 when 1500 then 1599 when 2000 then 1999 end');
    if n = d then raise exception 'tank price not found in %', f; end if;
    d := n; n := replace(d, 'base := panels * 100;', 'base := panels * 80;');
    if n = d then raise exception 'panel price not found in %', f; end if;
    d := n; n := replace(d, 'base := 1000;', 'base := 799;');
    if n = d then raise exception 'repair price not found in %', f; end if;
    execute n;
  end loop;
  d := pg_get_functiondef('public.offer_pool_for_user(boolean,integer,boolean,boolean,boolean)'::regprocedure);
  n := replace(replace(d, '₹100 per panel', '₹80 per panel'), '₹1,000 se shuru', '₹799 se shuru');
  if n = d then raise exception 'offer text not found'; end if;
  execute n;
end
$mig$;
