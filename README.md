# Pack de memes (skill do Claude Code)

Monta pack de memes pro Instagram sobre qualquer tema: carrossel de até 10 slides 1080x1350,
com memes em vídeo (com o áudio original) e memes em imagem com texto por cima. O Claude escolhe
as piadas, baixa os memes, monta, confere a fala e o volume de cada vídeo e entrega pra você aprovar.

![Exemplo de pack](exemplo/folha.png)

## Instalar

### 1. Programas

**Windows** (PowerShell):

```powershell
winget install Gyan.FFmpeg yt-dlp.yt-dlp OpenJS.NodeJS.LTS Python.Python.3.12 Git.Git
```

Feche e abra o PowerShell de novo, depois:

```powershell
pip install openai-whisper
npx playwright install chromium
```

**Mac**:

```bash
brew install ffmpeg yt-dlp node python git
pip3 install mlx-whisper
npx playwright install chromium
```

### 2. A skill

**Windows:**

```powershell
git clone https://github.com/natomussa/pack-de-memes "$HOME\.claude\skills\pack-de-memes"
```

**Mac:**

```bash
git clone https://github.com/natomussa/pack-de-memes ~/.claude/skills/pack-de-memes
```

### 3. Conferir

```bash
python ~/.claude/skills/pack-de-memes/scripts/pack.py checar
```

Tem que terminar em "Tudo pronto".

## Usar

No Claude Code, peça: **"faz um pack de memes sobre [tema] pro perfil [tal]"**.

Ele segue o passo a passo do `SKILL.md`: pauta com 10 situações, 6 vídeos e 4 imagens,
monta, confere e te manda os slides pra aprovar. Só posta depois do seu sim.

## Comandos do script

| Comando | O que faz |
|---|---|
| `pack.py checar` | confere se tudo está instalado |
| `pack.py buscar "termo"` | lista vídeos do YouTube |
| `pack.py baixar <pasta> <nome> <url>` | baixa o clipe, transcreve com tempo, mostra quadros e tarja |
| `pack.py imagem <pasta> <nome> <url>` | baixa a imagem do template |
| `pack.py render <pasta> [n]` | monta os slides do `pack.json` |
| `pack.py conferir <pasta>` | folha com todos os slides, fala e volume de cada vídeo |
| `pack.py enviar <pasta>` | versões leves pra subir no Instagram |

O `exemplo/pack.json` é o pack de bar e restaurante publicado em 11/12/2026, pra usar de molde.
