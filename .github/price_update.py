"""One-off: make app images load fast (disk cache + smaller decode). Run from the repo root."""
import pathlib
import subprocess

P = pathlib.Path
rep = []

f = P("lib/presentation/home_screen/widgets/home_web_sections.dart")
t = f.read_text(encoding="utf-8")
old = """  return Image.network(
    '$_imgBase$n.png$_imgVer',
    fit: fit,
    width: double.infinity,
    height: height,
    gaplessPlayback: true,
    loadingBuilder: (context, child, progress) {
      if (progress == null) return child;
      return Container(
        height: height,
        color: const Color(0xFF0B2A52).withOpacity(0.25),
      );
    },
    errorBuilder: (_, __, ___) => fallback ?? const SizedBox.shrink(),
  );"""
new = """  return CachedNetworkImage(
    imageUrl: '$_imgBase$n.png$_imgVer',
    fit: fit,
    width: double.infinity,
    height: height,
    memCacheWidth: 900,
    fadeInDuration: const Duration(milliseconds: 120),
    fadeOutDuration: Duration.zero,
    placeholder: (_, __) => Container(
      height: height,
      color: const Color(0xFF0B2A52).withOpacity(0.25),
    ),
    errorWidget: (_, __, ___) => fallback ?? const SizedBox.shrink(),
  );"""
imp_old = "import 'package:flutter/material.dart';"
imp_new = "import 'package:cached_network_image/cached_network_image.dart';\nimport 'package:flutter/material.dart';"
if old in t and imp_old in t and "cached_network_image" not in t:
    t = t.replace(old, new).replace(imp_old, imp_new, 1)
    f.write_text(t, encoding="utf-8")
    rep.append("OK: _webImage now uses CachedNetworkImage (disk cache, 900px decode)")
else:
    rep.append("PROBLEM: _webImage block or import not matched, nothing changed")

pub = P("pubspec.yaml")
pt = pub.read_text(encoding="utf-8")
if "version: 1.0.0+69" in pt:
    pub.write_text(pt.replace("version: 1.0.0+69", "version: 1.0.0+70"), encoding="utf-8")
    rep.append("OK: build number 69 -> 70")
else:
    rep.append("NOTE: pubspec version 1.0.0+69 not found, not bumped")

rep.append("")
rep.append("Other Image.network uses still in lib:")
for p in subprocess.check_output(["git", "ls-files", "lib"]).decode().split("\n"):
    p = p.strip()
    if p.endswith(".dart"):
        for n, line in enumerate(P(p).read_text(encoding="utf-8").split("\n"), 1):
            if "Image.network(" in line:
                rep.append(f"{p}:{n}")
P(".github/price_update_report.txt").write_text("\n".join(rep) + "\n", encoding="utf-8")
print("\n".join(rep))
