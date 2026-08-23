# Faturas Enel

Automacao para baixar faturas novas do site da Enel Brasil, salvar em uma pasta
do Google Drive e enviar por e-mail. Cada PDF e renomeado para
`Enel_AAAA-MM_valor.pdf` (ex: `Enel_2026-07_350.42.pdf`).

Faturas ja baixadas ficam registradas em `manifest.json` e nunca sao baixadas
ou enviadas de novo.

## Aviso importante sobre os seletores do site

Este script foi escrito sem acesso de rede ao site da Enel (ambiente de
desenvolvimento tem a internet restrita), entao os seletores CSS em
`src/enel_scraper.py` (dicionario `SELECTORS`) sao um ponto de partida
baseado em padroes comuns de portais, **nao foram validados contra a pagina
real**. Na primeira execucao, rode com o navegador visivel (`HEADLESS=false`,
ja e o padrao) e observe se o login e a listagem de faturas funcionam. Se
algum passo falhar, abra o DevTools do navegador (F12) na pagina da Enel,
identifique o seletor correto do elemento e ajuste o valor correspondente em
`SELECTORS`.

## Requisitos

- Python 3.10+
- Uma conta Google com Drive e Gmail (mesma conta, `edcarlos1alves@gmail.com`
  por padrao)
- Credenciais de login do site da Enel

## Instalacao

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

## Configuracao

1. Copie `.env.example` para `.env` e preencha `ENEL_LOGIN` e `ENEL_PASSWORD`.
2. Crie um projeto no [Google Cloud Console](https://console.cloud.google.com/),
   ative as APIs **Google Drive API** e **Gmail API**, crie uma credencial
   OAuth 2.0 do tipo "App para desktop" e baixe o arquivo JSON. Salve-o na
   raiz do projeto como `credentials.json`.

## Uso

```bash
python main.py
```

Na primeira execucao:
- Uma janela do navegador abre para o login na Enel. Se aparecer CAPTCHA,
  resolva manualmente — o script nao tenta automatizar isso.
- Uma janela do navegador (ou link no terminal) pede para autorizar o acesso
  ao Drive/Gmail da sua conta Google. Isso fica salvo em `token.json` e nao
  se repete nas proximas execucoes.

Depois, para baixar as faturas novas do mes, e so rodar `python main.py` de
novo (ex: uma vez por mes). Faturas ja processadas nao sao baixadas nem
reenviadas.

## Estrutura

- `src/enel_scraper.py` — login e download das faturas via Playwright
- `src/drive_uploader.py` — upload dos PDFs para a pasta do Drive
- `src/emailer.py` — envio do e-mail com os PDFs novos em anexo
- `src/manifest.py` — controle de faturas ja baixadas (`manifest.json`)
- `main.py` — orquestra o fluxo completo
