# Hylics 2: Tradução PT-BR

![Hylics 2 PT-BR](capa.png)

Tradução não oficial de **Hylics 2** (Mason Lindroth) para português brasileiro.

> 🇺🇸 *Unofficial Brazilian Portuguese translation mod for Hylics 2. Install instructions below (step 2 is all you need: extract into the game folder).*

> ⚠️ **Sobre a tradução:** o texto foi traduzido com auxílio de IA e está passando por revisão humana. Cerca de **40% já foi revisado**; os outros 60% ainda podem ter frases estranhas ou termos inconsistentes. Encontrou algo? Abra um [issue](https://github.com/NetoTTT/hylics2-ptbr/issues).

## O que é traduzido

- Diálogos de todos os NPCs, objetivos de missão e cutscenes
- Menus (título, pausa, batalha, opções) e mensagens de combate
- Descrições de itens, gestos e trajes
- Tela de configuração de controles
- Os textos manuscritos desenhados no cenário (controles da casa inicial e tutoriais), redesenhados com as letras do próprio jogo

**Nomes de itens, gestos, trajes e chaves foram mantidos em inglês de propósito** (ex.: `SOUL CRISPER`, `HOUSE KEY`), para você conseguir pesquisar guias e wikis. `FLESH` e `WILL` também ficam em inglês.

Nenhum arquivo do jogo é alterado: o mod troca os textos em tempo de execução.

## Download

Baixe o `Hylics2-PTBR-v1.0.0.zip` na aba **[Releases](https://github.com/NetoTTT/hylics2-ptbr/releases/latest)**.

## Requisitos

- Hylics 2 para **Windows** (Steam, GOG ou itch.io)

O pacote já inclui o [BepInEx 5.4.23.6 (x86)](https://github.com/BepInEx/BepInEx), o carregador de mods necessário.

## Instalação

1. Abra a pasta do jogo, a que contém `Hylics2_Windows.exe`.
   - Steam: botão direito no jogo → **Gerenciar** → **Ver arquivos locais**.
2. Extraia **todo o conteúdo do zip** dentro dessa pasta. Ela deve ficar assim:

   ```
   Hylics 2/
   ├── BepInEx/
   │   ├── core/
   │   └── plugins/Hylics2PtBr/
   ├── Hylics2_Windows_Data/
   ├── Hylics2_Windows.exe
   ├── doorstop_config.ini
   └── winhttp.dll
   ```
3. Abra o jogo normalmente. A primeira abertura demora alguns segundos a mais (o BepInEx se prepara).

Para confirmar que funcionou: o menu de título mostra **NOVO / CARREGAR / CONTROLES / SAIR**.

## Desinstalação

Apague da pasta do jogo: `BepInEx/`, `winhttp.dll`, `doorstop_config.ini` e `.doorstop_version`.

## Problemas comuns

| Sintoma | Solução |
|---|---|
| Jogo continua em inglês | Confira se `winhttp.dll` está **ao lado** do `Hylics2_Windows.exe`, e não numa subpasta. |
| Linux / Steam Deck (Proton) | Nas opções de inicialização do jogo na Steam, coloque: `WINEDLLOVERRIDES="winhttp=n,b" %command%` |
| Antivírus remove `winhttp.dll` | É o carregador do BepInEx (falso positivo comum). Adicione a pasta do jogo como exceção. |
| Algum texto aparece em inglês | O mod anota esses textos em `BepInEx/plugins/Hylics2PtBr/nao_traduzidos.txt`. Envie esse arquivo num issue. |

## Para quem quiser contribuir

As traduções ficam em `traducao/ptbr.txt` (no jogo: `BepInEx/plugins/Hylics2PtBr/ptbr.txt`), uma por linha, no formato:

```
original em inglês<TAB>tradução
```

- `\n` é quebra de linha.
- Linhas começando com `r:` são expressões regulares, usadas em frases com nomes variáveis (`$1`, `$2`... são os trechos capturados).
- Basta editar o arquivo e reabrir o jogo.

As imagens traduzidas ficam em `texturas/` e precisam manter o mesmo nome e tamanho da textura original.

## Estrutura do repositório

| Pasta | Conteúdo |
|---|---|
| `src/` | Código do plugin BepInEx (C#, .NET 3.5) |
| `traducao/` | `ptbr.txt` e as texturas manuscritas traduzidas |
| `tools/` | Scripts Python usados para gerar a tradução e as texturas |

Os scripts recebem os caminhos como argumentos opcionais, por exemplo:

```
python tools/gerar_ptbr.py hylics2_textos.xlsx traducao
```

### Compilar o plugin

Com o BepInEx já instalado no jogo:

```
cd src
dotnet build -c Release -p:GameDir="C:\caminho\para\Hylics 2"
```

A DLL sai em `src/bin/Release/net35/Hylics2PtBr.dll`. Copie para `BepInEx/plugins/Hylics2PtBr/` junto com o conteúdo de `traducao/`.

## Licença

Código, ferramentas e o trabalho de tradução: [MIT](LICENSE).
Hylics 2, seus textos originais, personagens e arte pertencem a Mason Lindroth e **não** são cobertos por essa licença (veja o [NOTICE](NOTICE)).

## Créditos

- **Hylics 2** © Mason Lindroth. Este é um projeto de fã, sem fins lucrativos, não afiliado ao autor. Você precisa ter o jogo original.
- Tradução e mod: **NetoTTT** ([github.com/NetoTTT](https://github.com/NetoTTT))
- [BepInEx](https://github.com/BepInEx/BepInEx) (LGPL-2.1) e [HarmonyX](https://github.com/BepInEx/HarmonyX) (MIT)
