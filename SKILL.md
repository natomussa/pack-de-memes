---
name: pack-de-memes
description: Monta pack de memes pro Instagram (carrossel de até 10 slides 1080x1350) sobre qualquer tema, misturando memes em vídeo com o áudio original e memes em imagem com texto por cima. Use quando pedirem "pack de memes", "carrossel de meme", "sexta dos memes", "faz uns memes sobre X", ou um banco de memes pra um tema, público ou perfil.
---

# Pack de memes

Faz o pack inteiro: escolhe as piadas, acha os memes certos, monta os slides, confere com os
próprios olhos e ouvidos e entrega pra aprovação. Serve pra qualquer tema: profissão, nicho,
data, notícia, produto, perfil pessoal.

O script `scripts/pack.py` faz a parte mecânica (baixar, transcrever, montar, conferir,
comprimir). Você faz a parte que importa: a piada.

## 0. Antes de tudo

Rode `python scripts/pack.py checar`. Se faltar algo, instale (ver README.md) antes de seguir.

Crie uma pasta pro pack (ex.: `packs/2026-12-11-tema/`) e copie `exemplo/pack.json` pra dentro.

## 1. Entender o tema e o público

Se não foi dito, pergunte numa mensagem só:
- **Tema e público:** de quem é a dor? (ex.: dono de bar, dentista, mãe de primeira viagem, dev júnior)
- **Perfil:** onde vai ser postado e qual o tom (marca, pessoal, nicho)
- **Assunto a evitar:** política, nomes, concorrentes, o que for vetado no perfil

Se o pack é de uma marca ou produto, liste as funções ou situações reais que ela resolve. **Cada
slide zoa uma situação diferente.** Pack que bate na mesma tecla 10 vezes é reprovado.

## 2. A pauta: 10 piadas, uma por situação

Padrão: **10 slides, 6 em vídeo e 4 em imagem, intercalados** (vídeo, imagem, vídeo...). Abra
e feche com vídeo, que segura mais.

Para cada slide escreva:
- **Situação:** uma cena concreta e específica do dia a dia do público, com número, hora ou
  nome de coisa. "14 kg de picanha que sumiram" é bom. "Problemas no estoque" é ruim.
- **Meme:** o que reage a ela.
- **Legenda do cartão:** a situação em uma frase que termina com dois pontos, preparando a
  reação do meme. Ex.: "Dono perguntando pro gerente onde foram parar os 14 kg de picanha. O gerente:"

Regras da piada:
- A graça está no encaixe exato entre a cena e a reação do meme. Se precisa explicar, troca.
- Específico vence genérico. Gíria e detalhe do público vencem frase de efeito.
- Zoa a situação, nunca uma pessoa real nem um grupo.
- Sem emoji, sem travessão (—) e sem "não é X, é Y" na legenda e no texto.

Mostre a pauta pra quem pediu antes de baixar qualquer coisa, se ele quiser aprovar a direção.

## 3. Memes em vídeo (o que mais engaja)

**Use meme brasileiro clássico, com o áudio original.** São os que o público reconhece em
meio segundo. Exemplos que funcionam (vá além deles, procure o que encaixa na cena):

| Meme | Bom pra reação de |
|---|---|
| Faustão "Errou!" | tentativa frustrada, palpite errado |
| "Irineu, você não sabe nem eu" | ninguém sabe a resposta |
| Xuxa "Aham, Cláudia, senta lá" | desculpa que ninguém acredita |
| Chaves "Ai que burro, dá zero pra ele" | erro bobo, conta errada |
| "Que deselegante" | falta de noção, hora errada |
| "Calma, calabreso" | pânico, susto com número |
| Nazaré confusa, "Ele gosta" etc. | confusão, ironia |

Como achar e baixar:
1. `python scripts/pack.py buscar "nome do meme original"`: lista id, duração e título.
   Prefira os de 3 a 20 segundos com "original" no título.
2. `python scripts/pack.py baixar <pasta> <nome> "https://www.youtube.com/watch?v=<id>"`.
   Ele baixa, **transcreve a fala com o tempo** de cada frase, gera a tira de quadros e avisa se
   tem tarja preta (com o `corte` pronto pra colar).
3. **Olhe a tira de quadros** (`clipes/<nome>-quadros.png`) e **leia a transcrição**. O
   resultado da busca às vezes é outro vídeo. Confirme que a cena e a fala são as do meme.
4. No `pack.json`, use `de` e `ate` pela transcrição: comece uns 0,2 s antes da fala e termine
   uns 0,2 s depois. **Nunca corte palavra.** Bordão curto (menos de 4 s) leva `"repetir": 2`
   ou 3, pro slide ficar com 5 a 8 segundos.

Reprovados (não use):
- GIF mudo (Tenor, Giphy). Meme em vídeo sem o áudio original perde a graça.
- Vinheta parada com letreiro escrito por cima (ex.: "OH LOUCO MEU" em letra amarela). Parece
  barato. Procure a cena de verdade.
- Clipe com marca d'água grande, legenda em inglês embutida, ou de qualidade ruim. Quando a
  marca d'água é pequena e fica na borda, corte com `"corte": "iw:ih*0.9:0:ih*0.1"`.

## 4. Memes em imagem

Templates clássicos com texto por cima: mãe na piscina, "isso é um pombo?", astronautas
("sempre foi"), carta do UNO, Doge forte e fraco, palhaço se maquiando, ônibus, Drake.

1. Ache o template limpo, sem texto, no imgflip: abra `https://imgflip.com/memetemplates`,
   pegue o link da imagem (`https://i.imgflip.com/xxxx.jpg`).
2. `python scripts/pack.py imagem <pasta> <nome> "<url>"`.
3. No `pack.json`, cada texto tem `x`, `y` e `w` em % da imagem, `tam` em px e `escuro: true`
   quando vai sobre fundo claro (carta do UNO, quadro branco). O texto sai em Anton maiúsculo
   com contorno preto, como meme de verdade.
4. Com `legenda`, a imagem vai num cartão branco com a frase em cima. Sem legenda, a imagem
   ocupa o slide inteiro (use `largura` até 1000).

Não repita templates de um pack recente do mesmo perfil. Pergunte quais já saíram se não souber.

## 5. Montar

`python scripts/pack.py render <pasta>` monta tudo em `slides/` (`slide-01.mp4`,
`slide-02.png`...). Pra refazer um só: `render <pasta> 4`.

## 6. Conferir antes de mostrar (obrigatório)

`python scripts/pack.py conferir <pasta>`:
- gera `folha.png` com todos os slides. **Abra e olhe**: texto cortado, texto em cima de rosto,
  letra pequena, tarja preta, cena errada.
- transcreve cada vídeo **já montado** e mede o volume. A fala tem que sair inteira, sem
  palavra comida, e o volume perto de -16 LUFS em todos.

Corrija no `pack.json`, rode `render` só do slide e `conferir` de novo. Só mostre quando passar.

## 7. Entregar pra aprovação

Mande a folha e todos os slides, na ordem, com uma linha por slide: número, situação, meme.
Escreva a legenda do post:
- abre com o nome do quadro ou uma frase que segura ("Sexta dos memes, edição 1.")
- um parágrafo que cita 4 ou 5 das situações do pack
- "Se tu trabalha com X, já viveu pelo menos três desses."
- pede pra marcar alguém, citando o meme mais forte ("Marca o gerente que respondeu Irineu")
- 5 a 8 hashtags do nicho, sem emoji

**Nunca poste sem o sim de quem pediu.** Slide reprovado se refaz, não se defende.

## 8. Postar (depois do sim)

1. `python scripts/pack.py enviar <pasta>`: cria `enviar/` com versões leves (o Instagram pelo
   navegador trava com arquivo grande).
2. No Instagram web, na conta certa: Criar > Postar > selecionar os 10 arquivos de `enviar/` na
   ordem.
3. **Cortar: escolha 4:5** (o padrão é 1:1 e corta o slide).
4. Editar: na capa do 1º vídeo, arraste a seleção pra um quadro com imagem (o primeiro costuma
   ser preto). Deixe "Som ativado" ligado.
5. Cole a legenda. **Não aperte Esc** com a sugestão de hashtag aberta: ele pergunta se quer
   descartar o post. Clique fora.
6. Compartilhar. Abra o perfil e pegue o link do post.

## Lições que custaram caro

- Pack só de uma situação (ex.: só checklist) foi reprovado. Uma situação diferente por slide.
- Pack reaproveitando os templates da semana anterior foi reprovado.
- GIF mudo do Tenor foi reprovado. O áudio original é o que faz rir.
- Vinheta do Faustão com letreiro amarelo foi reprovada como "uma merda". Cena real.
- Busca do YouTube trouxe vídeo errado com o mesmo nome. Sempre ler a transcrição.
- yt-dlp com erro 403: atualize o yt-dlp e tente de novo, uma vez.
- Deepfake de gente real (ex.: Silvio Santos com marca @deep_synth) apareceu na busca. Olhe a
  tira de quadros procurando marca de IA e descarte.
- Confira a origem do meme antes de usar. "Já acabou, Jéssica?" é briga de rua entre meninas e
  "Nunca nem vi" vem de reportagem de agressão à mulher: ambos vetados. Político (ex.: "Glória a
  Deuxxx", do Cabo Daciolo) também fica fora.
- Baixar vários clipes num loop do zsh com `set -- $a` não separa nome e id (zsh não divide
  variável sem aspas) e o `baixar` falha com `KeyError: 'streams'`. Rode um `baixar` por linha.
