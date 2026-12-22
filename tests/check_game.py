#!/usr/bin/env python3
"""Verificações estáticas para o protótipo ECHO RUN."""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML_FILE = ROOT / "index.html"

REQUIRED_IDS = {
    "gameCanvas", "arena", "startOverlay", "pauseOverlay", "upgradeOverlay",
    "gameOverOverlay", "startButton", "resumeButton", "upgradeGrid",
    "playAgainButton", "dashButton", "touchStick", "soundButton",
    "pauseButton", "bestScore", "waveLabel", "waveTimer", "waveProgress",
    "killCount", "scoreValue", "hpText", "hpFill", "levelText", "xpText",
    "xpFill", "bossHealth", "bossHpFill", "toast", "missionStatus",
    "buildStatus", "nextEvent", "finalScore", "finalKills", "finalWave",
}


class GameHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.inline_scripts: list[str] = []
        self._inside_inline_script = False
        self._current_script: list[str] = []
        self.external_scripts: list[str] = []
        self.external_stylesheets: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        element_id = values.get("id")
        if element_id:
            self.ids.append(element_id)
        if tag == "script":
            source = values.get("src")
            if source:
                self.external_scripts.append(source)
            else:
                self._inside_inline_script = True
                self._current_script = []
        if tag == "link" and values.get("rel", "").lower() == "stylesheet":
            href = values.get("href", "")
            if href.startswith(("http://", "https://", "//")):
                self.external_stylesheets.append(href)

    def handle_data(self, data: str) -> None:
        if self._inside_inline_script:
            self._current_script.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "script" and self._inside_inline_script:
            self.inline_scripts.append("".join(self._current_script))
            self._current_script = []
            self._inside_inline_script = False


def fail(message: str) -> None:
    print(f"FALHA: {message}")
    raise SystemExit(1)


def main() -> int:
    if not HTML_FILE.is_file():
        fail("index.html não foi encontrado.")

    source = HTML_FILE.read_text(encoding="utf-8")
    parser = GameHTMLParser()
    parser.feed(source)
    parser.close()

    duplicates = sorted({item for item in parser.ids if parser.ids.count(item) > 1})
    if duplicates:
        fail("IDs HTML duplicados: " + ", ".join(duplicates))

    missing = sorted(REQUIRED_IDS - set(parser.ids))
    if missing:
        fail("Elementos obrigatórios ausentes: " + ", ".join(missing))

    if len(parser.inline_scripts) != 1:
        fail(f"Era esperado um único bloco JavaScript; encontrados {len(parser.inline_scripts)}.")

    if parser.external_scripts or parser.external_stylesheets:
        fail("O jogo deve continuar sem scripts ou folhas de estilo externos.")

    script = parser.inline_scripts[0]
    referenced_ids = set(re.findall(r'\$\(["\']#([A-Za-z][\w-]*)["\']\)', script))
    missing_references = sorted(referenced_ids - set(parser.ids))
    if missing_references:
        fail("O JavaScript referencia IDs que não existem no HTML: " + ", ".join(missing_references))

    if "requestAnimationFrame(loop)" not in script:
        fail("O ciclo principal de animação não foi encontrado.")
    if "function triggerLevelUp()" not in script:
        fail("O tratamento de evolução e experiência não foi encontrado.")
    if "pointerdown" not in script or "keydown" not in script:
        fail("Os controles de toque e teclado precisam estar presentes.")
    if 'keys.has("arrowright")' not in script or 'keys.has("arrowup")' not in script:
        fail("A arrancada deve respeitar a direção do teclado.")

    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8") as temporary:
        temporary.write(script)
        temporary.flush()
        try:
            checked = subprocess.run(
                ["node", "--check", temporary.name],
                capture_output=True,
                text=True,
                check=False,
            )
        except FileNotFoundError:
            fail("Node.js não está instalado no ambiente de verificação.")
        if checked.returncode != 0:
            print(checked.stdout)
            print(checked.stderr)
            fail("O JavaScript contém erro de sintaxe.")

    print("APROVADO: HTML analisado, IDs sem duplicação, referências válidas e sem dependências externas.")
    print("APROVADO: JavaScript validado com node --check.")
    print(f"Resumo: {len(parser.ids)} IDs únicos, {len(referenced_ids)} referências de interface verificadas.")
    print("Atenção: verificações estáticas não substituem um teste visual e jogável em navegador.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
