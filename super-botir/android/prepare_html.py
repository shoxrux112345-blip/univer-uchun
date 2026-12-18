"""Make the game work offline inside the Android WebView: local fonts instead of Google Fonts, plus the native bridge."""
import re, sys, pathlib

src, dst = sys.argv[1], sys.argv[2]
h = pathlib.Path(src).read_text()
h = re.sub(r'<link rel="preconnect"[^>]*>\n', "", h)
link = re.search(r'<link rel="stylesheet" href="https://fonts.googleapis.com[^>]*>\n', h).group(0)
faces = [("Baloo 2", 600, "baloo-2-latin-600-normal"), ("Baloo 2", 800, "baloo-2-latin-800-normal"), ("Nunito", 600, "nunito-latin-600-normal"),
         ("Nunito", 800, "nunito-latin-800-normal"), ("Amiri", 400, "amiri-arabic-400-normal"), ("Noto Sans Symbols 2", 400, "noto-sans-symbols-2-symbols-400-normal")]
css = "<style>\n" + "\n".join(f'@font-face{{font-family:"{f}";font-weight:{w};font-style:normal;font-display:swap;src:url("fonts/{n}.woff2") format("woff2")}}' for f, w, n in faces) + "\n</style>\n"
h = h.replace(link, css)
bridge = """<script>
(function () {
  if (!window.AndroidTTS) return;
  window.__ttsReady = function () { voice = { lang: "native" }; };
  if (AndroidTTS.ready()) __ttsReady();
  speak = function (text) { if (!state.sound || !voice || !text) return; try { AndroidTTS.speak(String(text).replace(/[^\\p{L}\\p{N}\\s'.,!?+\\-=]/gu, "")); } catch (e) {} };
  window.__back = function () {
    if (!$("reveal").hidden) { $("reveal").hidden = true; return "ok"; }
    if (curScreen === "s-start") return "exit";
    if (curScreen === "s-map") { show("s-start"); return "ok"; }
    renderMap(); return "ok";
  };
})();
</script>
"""
assert h.count("</body>") == 1
pathlib.Path(dst).write_text(h.replace("</body>", bridge + "</body>"))
