# SOS TI: Guia Visual de Autoatendimento (Python / Flask)

Versão em **Python + Flask** mantendo integralmente o layout, a responsividade, a acessibilidade e as funções já publicadas para o Google Sites: 23 guias em 6 categorias (incluindo limpeza da fila de impressões), 34 prints mapeados (`win10`, `win11` e `geral`), testadores ao vivo, Limite de Segurança, Lightbox e gerador de chamado.

## Estrutura do Projeto

```text
sos-ti-python/
├── .vscode/
│   ├── settings.json           # Interpretador .venv e formatação padrão
│   ├── extensions.json         # Extensões Python, Pylance, Black e GitLens
│   └── launch.json             # Depuração F5 direto no Flask
├── api/
│   └── index.py                # Entrypoint WSGI para a Vercel
├── data/
│   ├── __init__.py
│   └── guides.py               # 6 categorias, 23 guias, 34 prints e regras de segurança
├── services/
│   ├── __init__.py
│   └── catalog.py              # Varredura real dos prints, busca e geração de chamado
├── templates/
│   └── index.html              # Template Jinja2 com o mesmo layout do portal
├── static/
│   ├── css/styles.css          # Estilos originais, alto contraste e responsividade
│   ├── js/testers.js           # Testadores ao vivo de teclado, som/mic e câmera
│   ├── js/app.js               # Controlador integrado às APIs Flask
│   └── prints/
│       ├── CHECKLIST_PRINTS.md # Checklist dos 34 prints reais
│       ├── win10/              # 11 prints Windows 10 Pro
│       ├── win11/              # 11 prints Windows 11 Pro
│       └── geral/              # 12 prints gerais
├── config.py                   # Configurações e variáveis de ambiente
├── app.py                      # Aplicação Flask e rotas REST/HTML
├── requirements.txt            # Dependência mínima (Flask)
├── vercel.json                 # Headers CSP para Google Sites, cache e rewrite
├── .env.example                # Modelo de variáveis de ambiente
└── .gitignore                  # Ignora .venv, __pycache__, .env e temporários
```

## Rodar no VS Code (Windows)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Acesse `http://127.0.0.1:5000` (ou aperte **F5** no VS Code usando o `launch.json`).

## Rodar no Linux / Ubuntu

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

## Endpoints disponíveis

- `GET /` — Interface web completa com dados e status dos prints injetados pelo servidor.
- `GET /api/guides?os=all|win10|win11&category=...&q=...` — Consulta JSON filtrável.
- `GET /api/prints/status` — Varredura ao vivo da pasta `static/prints/` com totais e status por arquivo.
- `POST /api/tickets/preview` — Formatação de chamado com protocolo e data/hora do servidor.
- `GET /health` — Verificação rápida de disponibilidade da aplicação.

## GitHub e Vercel

```bash
git init
git add .
git commit -m "feat: reestruturacao do portal SOS TI em Python Flask"
git branch -M main
git remote add origin https://github.com/SEU_USUARIO/sos-ti-python.git
git push -u origin main
```

Na Vercel: importe o repositório, mantenha o diretório raiz `./` e faça o deploy (a plataforma detecta `api/index.py`, `requirements.txt` e `vercel.json`). Depois incorpore a URL HTTPS gerada no Google Sites via **Inserir > Incorporar > Por URL > Página inteira**.
