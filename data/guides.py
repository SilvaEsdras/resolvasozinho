"""Base de dados estruturada do SOS TI.

Contem:
- 7 opcoes de filtro de categoria (Todos + 6 categorias tematicas)
- 23 guias de autoatendimento (incluindo limpeza da fila de impressoes)
- 34 prints mapeados (11 win10 + 11 win11 + 12 geral)
- 4 regras obrigatorias de Limite de Seguranca
"""

CATEGORIES = [
    {"id": "all", "name": "Todos os Problemas", "icon": "📋"},
    {"id": "energia", "name": "Energia, Tela e Vídeo", "icon": "🖥️"},
    {"id": "perifericos", "name": "Periféricos e Áudio", "icon": "🎧"},
    {"id": "rede", "name": "Rede e Navegadores", "icon": "🌐"},
    {"id": "impressoras", "name": "Impressoras e Scanners", "icon": "🖨️"},
    {"id": "windows", "name": "Windows e Aplicativos", "icon": "🪟"},
    {"id": "contas", "name": "Contas, E-mail e Arquivos", "icon": "🔐"},
]

SAFETY_RULES = [
    "Nunca abrir gabinetes, notebooks, fontes ou impressoras (além das tampas de acesso a papel e toner).",
    "Nunca forçar cabos tortos, desconectar cabeamento de switches/racks ou religar nobreak/equipamento com cheiro de queimado ou estalo elétrico.",
    'Nunca baixar "programas de correção", drivers ou rodar comandos encontrados na internet.',
    'Nunca desativar o antivírus/firewall ou compartilhar senhas com colegas para "testar em outra máquina".',
]

GUIDES = [
    # 1. ENERGIA, TELA E VIDEO
    {
        "id": 1,
        "category": "energia",
        "title": "PC ou monitor não liga",
        "summary": "Equipamento totalmente apagado, sem luzes acesas ou sem barulho de ventoinha.",
        "shortcuts": [],
        "steps": [
            "Confirme se a régua de energia ou o nobreak está ligado na tomada e com o botão ligado.",
            "Teste o equipamento em outra tomada que você sabe que funciona.",
            "Empurre com firmeza o cabo de força na parte de trás do gabinete e na parte de trás do monitor.",
        ],
        "validation": "LED de energia acende ou cooler (ventoinha) começa a girar.",
        "prints": [
            {
                "scope": "geral",
                "file": "01_pc_nao_liga",
                "label": "Foto real (Geral)",
                "captureGuide": "Tire foto da parte traseira de um gabinete/monitor e da régua/nobreak. Coloque setas vermelhas no botão liga/desliga da régua e no encaixe firme do cabo de força.",
            }
        ],
    },
    {
        "id": 2,
        "category": "energia",
        "title": 'Monitor mostra "Sem Sinal"',
        "summary": "A luz do PC está acesa, mas a tela fica preta com aviso de Sem Sinal ou No Signal.",
        "shortcuts": [],
        "steps": [
            "Verifique se o cabo de vídeo (HDMI, DisplayPort ou VGA) está bem encaixado no monitor e no computador.",
            "Aperte o botão Input ou Source no monitor para alternar até a entrada correta.",
            "Mexa no mouse ou aperte uma tecla (como Espaço) para tirar o computador do modo de suspensão.",
        ],
        "validation": "A imagem da área de trabalho aparece na tela.",
        "prints": [
            {
                "scope": "geral",
                "file": "02_monitor_sem_sinal",
                "label": "Foto real (Geral)",
                "captureGuide": "Tire foto dos conectores HDMI/DisplayPort/VGA e do botão físico Input/Source do monitor padrão da empresa. Destaque com círculo vermelho o botão de troca de entrada.",
            }
        ],
    },
    {
        "id": 3,
        "category": "energia",
        "title": "Segunda tela ou projetor não funciona",
        "summary": "O monitor auxiliar ou projetor não mostra a imagem do computador.",
        "shortcuts": ["Win + P"],
        "steps": [
            "Pressione as teclas Win + P juntas no teclado.",
            "No menu lateral que abrir, clique em Duplicar (mesma imagem) ou Estender (duas telas lado a lado).",
            "Se continuar sem imagem, desconecte e conecte novamente o cabo HDMI ou o adaptador.",
        ],
        "validation": "O conteúdo aparece exibido corretamente nos dois displays.",
        "prints": [
            {
                "scope": "win10",
                "file": "03_segunda_tela_win10",
                "label": "Windows 10 Pro",
                "captureGuide": 'Aperte Win + P no Windows 10 Pro e capture o painel lateral "Projetar" aberto. Marque com retângulo vermelho as opções "Duplicar" e "Estender".',
            },
            {
                "scope": "win11",
                "file": "03_segunda_tela_win11",
                "label": "Windows 11 Pro",
                "captureGuide": 'Aperte Win + P no Windows 11 Pro e capture o painel flutuante "Transmitir / Projetar" no canto inferior direito. Destaque "Duplicar" e "Estender".',
            },
        ],
    },
    {
        "id": 4,
        "category": "energia",
        "title": "Tela com zoom gigante ou invertida",
        "summary": "Letras gigantes no navegador ou toda a imagem do Windows virada de lado/ponta-cabeça.",
        "shortcuts": ["Ctrl + 0"],
        "steps": [
            "Se o zoom gigante estiver apenas no navegador, pressione Ctrl + 0 para voltar para 100%.",
            "Se a tela inteira do Windows virou de lado ou de cabeça para baixo, abra Configurações > Sistema > Tela.",
            'Em "Orientação da tela", escolha "Paisagem" e clique em Manter alterações.',
        ],
        "validation": "O layout retorna ao tamanho normal e posição legível.",
        "prints": [
            {
                "scope": "win10",
                "file": "04_tela_orientacao_win10",
                "label": "Windows 10 Pro",
                "captureGuide": 'No Windows 10 Pro, abra Configurações > Sistema > Vídeo. Destaque com seta vermelha o campo "Orientação da tela" selecionado em "Paisagem".',
            },
            {
                "scope": "win11",
                "file": "04_tela_orientacao_win11",
                "label": "Windows 11 Pro",
                "captureGuide": 'No Windows 11 Pro, abra Configurações > Sistema > Tela. Destaque com seta vermelha o seletor "Orientação da tela" marcado como "Paisagem".',
            },
        ],
    },
    # 2. PERIFERICOS
    {
        "id": 5,
        "category": "perifericos",
        "title": "Mouse ou teclado não responde",
        "summary": "A seta do mouse não se mexe ou o teclado não digita nada.",
        "shortcuts": [],
        "steps": [
            "Retire o cabo USB e conecte em outra porta USB direta do computador (evite hubs ou extensores soltos).",
            "Se for sem fio, olhe a chave ON/OFF embaixo do mouse/teclado e confirme que está em ON.",
            "Troque as pilhas (ou coloque para carregar) e confira se o mini receptor USB está plugado no PC.",
        ],
        "validation": "O cursor do mouse volta a se mover ou as luzes (LEDs) do teclado acendem.",
        "prints": [
            {
                "scope": "geral",
                "file": "05_mouse_teclado_usb",
                "label": "Foto real (Geral)",
                "captureGuide": "Fotografe as portas USB traseiras/frontais do PC e a parte de baixo de um mouse sem fio mostrando a chave ON/OFF e o mini receptor USB.",
            }
        ],
    },
    {
        "id": 6,
        "category": "perifericos",
        "title": "Números não digitam ou acentos saem errados",
        "summary": "Teclado numérico lateral não funciona ou tecla ç/acentos saem trocados.",
        "shortcuts": ["Win + Barra de Espaço", "Num Lock"],
        "tester": "keyboard",
        "steps": [
            "Aperte a tecla Num Lock uma vez para ativar o bloco numérico lateral.",
            "Pressione Win + Barra de Espaço e escolha Português (Brasil - ABNT2).",
            "Confira se o Caps Lock não está ativado por engano e faça o teste logo abaixo.",
        ],
        "validation": "Teclas ç, acentos e teclado numérico funcionam normalmente.",
        "prints": [
            {
                "scope": "win10",
                "file": "06_teclado_abnt2_win10",
                "label": "Windows 10 Pro",
                "captureGuide": 'No Windows 10 Pro, clique no indicador "POR PTB2" ao lado do relógio na barra de tarefas e tire print do menu com "Português (Brasil) - ABNT2" destacado.',
            },
            {
                "scope": "win11",
                "file": "06_teclado_abnt2_win11",
                "label": "Windows 11 Pro",
                "captureGuide": 'No Windows 11 Pro, aperte Win + Barra de Espaço ou clique em "POR PTB2" na barra inferior e capture o seletor destacando "Português (Brasil) - ABNT2".',
            },
        ],
    },
    {
        "id": 7,
        "category": "perifericos",
        "title": "Sem som ou microfone mudo em reuniões",
        "summary": "Você não ouve a reunião ou ninguém consegue ouvir sua voz no Teams, Meet ou Zoom.",
        "shortcuts": [],
        "tester": "audio",
        "steps": [
            "Clique no ícone de alto-falante no canto inferior direito e escolha o dispositivo certo (headset em vez de monitor).",
            "Verifique se há um botão físico de mute (mudo) apertado no cabo do fone ou no próprio headset.",
            "Dentro do Teams, Google Meet ou Zoom, abra Configurações de Áudio e confirme o microfone e o alto-falante selecionados.",
        ],
        "validation": "A barra de teste de áudio/microfone oscila quando você fala e você ouve o som de teste.",
        "prints": [
            {
                "scope": "win10",
                "file": "07_audio_saida_win10",
                "label": "Windows 10 Pro",
                "captureGuide": "No Windows 10 Pro, clique no ícone de volume perto do relógio e clique na setinha para cima do dispositivo de saída. Marque com seta vermelha a seleção do Headset.",
            },
            {
                "scope": "win11",
                "file": "07_audio_saida_win11",
                "label": "Windows 11 Pro",
                "captureGuide": "No Windows 11 Pro, clique no bloco de som/rede no canto inferior direito e depois no ícone de saída de áudio (ao lado da barra de volume). Destaque o Headset.",
            },
        ],
    },
    {
        "id": 8,
        "category": "perifericos",
        "title": "Câmera preta ou bloqueada",
        "summary": "O vídeo não aparece na chamada ou o navegador avisa que a câmera está bloqueada.",
        "shortcuts": [],
        "tester": "camera",
        "steps": [
            "Olhe no topo da tela do notebook se existe uma trava física deslizante cobrindo a lente da câmera e deslize para abrir.",
            "Feche outros aplicativos (como Teams, Zoom ou WhatsApp) que possam estar ocupando a câmera ao mesmo tempo.",
            "No navegador, clique no ícone de cadeado ou permissões ao lado do endereço do site e libere a opção Câmera.",
        ],
        "validation": "A prévia de vídeo carrega normalmente na chamada ou no testador abaixo.",
        "prints": [
            {
                "scope": "geral",
                "file": "08_camera_permissao",
                "label": "Navegador / Notebook (Geral)",
                "captureGuide": 'Capture a barra de endereço do Chrome/Edge com o menu de permissões aberto mostrando a chave "Câmera" ativada (pode montar lado a lado com foto da trava física do notebook).',
            }
        ],
    },
    # 3. REDE, INTERNET E NAVEGADORES
    {
        "id": 9,
        "category": "rede",
        "title": "Sem internet no Wi-Fi",
        "summary": "O notebook está sem conexão ou conectado na rede errada.",
        "shortcuts": [],
        "steps": [
            "Confira se o Modo Avião está desativado no menu de rede.",
            "Verifique se você está na rede Wi-Fi corporativa correta (e não em uma rede de visitantes).",
            "Clique em Desconectar na rede atual, aguarde 5 segundos e clique em Conectar novamente.",
        ],
        "validation": 'O ícone de Wi-Fi mostra o status "Conectado, seguro".',
        "prints": [
            {
                "scope": "win10",
                "file": "09_wifi_conectar_win10",
                "label": "Windows 10 Pro",
                "captureGuide": 'No Windows 10 Pro, abra a lista de redes Wi-Fi no canto inferior direito. Destaque com setas vermelhas o botão "Modo Avião" (desligado) e a rede corporativa "Conectado, seguro".',
            },
            {
                "scope": "win11",
                "file": "09_wifi_conectar_win11",
                "label": "Windows 11 Pro",
                "captureGuide": 'No Windows 11 Pro, abra as Configurações Rápidas (ícone de Wi-Fi/Som), entre na seta do Wi-Fi e destaque "Modo Avião" desligado e a rede corporativa "Conectado, seguro".',
            },
        ],
    },
    {
        "id": 10,
        "category": "rede",
        "title": "Sem internet no cabo",
        "summary": "Computador de mesa ou notebook no cabo de rede mostra ícone de globo sem acesso.",
        "shortcuts": [],
        "steps": [
            "Solte o cabo de rede (conector RJ45) atrás do computador e também na tomada de rede na parede.",
            'Encaixe novamente as duas pontas com firmeza até ouvir o "clique" da trava plástica.',
            "Olhe na entrada do cabo atrás do computador se a luzinha (LED) da placa de rede acendeu.",
        ],
        "validation": "O ícone de computador conectado aparece na barra de tarefas sem sinal de alerta.",
        "prints": [
            {
                "scope": "geral",
                "file": "10_cabo_rede_rj45",
                "label": "Foto real (Geral)",
                "captureGuide": "Tire foto do conector RJ45 encaixado na porta de rede com o LED aceso (verde/âmbar) e da tomada de parede. Destaque o LED e a trava do conector.",
            }
        ],
    },
    {
        "id": 11,
        "category": "rede",
        "title": "Sistema interno não abre (Home Office)",
        "summary": "Sistemas da empresa ou pastas da rede não carregam trabalhando de fora.",
        "shortcuts": [],
        "steps": [
            "Abra o programa de VPN da empresa (próximo ao relógio ou no Menu Iniciar) e confira se está conectado.",
            "Se estiver desconectado, clique em Conectar e informe suas credenciais.",
            "Abra um site comum (como google.com) para confirmar se a sua internet local está funcionando.",
        ],
        "validation": "O sistema corporativo carrega normalmente a tela de login.",
        "prints": [
            {
                "scope": "geral",
                "file": "11_vpn_conectar",
                "label": "Cliente VPN (Geral)",
                "captureGuide": 'Tire print da janela do cliente VPN utilizado na instituição (ex.: FortiClient, OpenVPN, GlobalProtect) mostrando o status "Conectado" e o botão de conexão.',
            }
        ],
    },
    {
        "id": 12,
        "category": "rede",
        "title": "Site travado, desconfigurado ou erro de login",
        "summary": "Página carrega quebrada, gira sem parar ou não aceita login mesmo com senha certa.",
        "shortcuts": ["Ctrl + F5", "Ctrl + Shift + N"],
        "steps": [
            "Aperte Ctrl + F5 na página com erro para forçar um recarregamento limpo.",
            "Se continuar falhando, abra uma Janela Anônima usando Ctrl + Shift + N e tente acessar por lá.",
            "Limpe o cache e os cookies do navegador (Ctrl + Shift + Delete) ou teste em um segundo navegador (Edge/Chrome).",
        ],
        "validation": "A página carrega corretamente o visual e permite fazer login sem erro.",
        "prints": [
            {
                "scope": "geral",
                "file": "12_navegador_cache_anonima",
                "label": "Navegador (Geral)",
                "captureGuide": 'Capture a janela "Limpar dados de navegação" (Ctrl + Shift + Delete) no Chrome ou Edge, destacando "Cookies" e "Imagens e arquivos em cache" e o botão Limpar dados.',
            }
        ],
    },
    # 4. IMPRESSORAS E SCANNERS
    {
        "id": 13,
        "category": "impressoras",
        "title": "Mandei imprimir e não saiu nada",
        "summary": "Você clicou em imprimir, mas o papel não sai na impressora do setor.",
        "shortcuts": ["Ctrl + P"],
        "steps": [
            'Antes de imprimir, confira no campo "Impressora" se escolheu a máquina física correta (evite "Microsoft Print to PDF").',
            "Olhe no visor físico da impressora se há aviso de falta de papel, tampa aberta ou toner vazio.",
            'Abra a fila de impressão no Windows e confira se "Pausar impressão" ou "Usar impressora offline" não estão marcados.',
        ],
        "validation": "O documento entra na fila ativa e a impressora começa a imprimir a folha.",
        "prints": [
            {
                "scope": "win10",
                "file": "13_impressora_padrao_win10",
                "label": "Windows 10 Pro",
                "captureGuide": 'No Windows 10 Pro, capture a janela de impressão com a impressora física selecionada (e não PDF) ou a janela da fila com o menu "Impressora" aberto mostrando "Pausar" e "Offline" desmarcados.',
            },
            {
                "scope": "win11",
                "file": "13_impressora_padrao_win11",
                "label": "Windows 11 Pro",
                "captureGuide": 'No Windows 11 Pro, abra Configurações > Bluetooth e dispositivos > Impressoras e scanners, clique na impressora e destaque "Abrir fila de impressão" e o status "Ociosa/Pronta".',
            },
        ],
    },
    {
        "id": 14,
        "category": "impressoras",
        "title": "Limpeza da fila de impressões",
        "summary": "Vários documentos travaram na fila bloqueando novas impressões no setor.",
        "shortcuts": [],
        "steps": [
            "Abra a fila da impressora no Windows (Configurações > Impressoras e scanners > clique na impressora > Abrir fila de impressão).",
            "Para cancelar um documento travado, clique com o botão direito sobre ele e selecione Cancelar.",
            'Para limpar toda a fila de uma vez, clique em Impressora (Win 10) ou nos três pontinhos "..." (Win 11) e escolha Cancelar todos os documentos.',
        ],
        "validation": "A lista da fila de impressão fica completamente vazia e o próximo envio imprime normalmente.",
        "prints": [
            {
                "scope": "win10",
                "file": "14_limpar_fila_win10",
                "label": "Windows 10 Pro",
                "captureGuide": 'No Windows 10 Pro, abra a janela clássica da fila de impressão, clique no menu superior "Impressora" e destaque com seta vermelha a opção "Cancelar todos os documentos".',
            },
            {
                "scope": "win11",
                "file": "14_limpar_fila_win11",
                "label": "Windows 11 Pro",
                "captureGuide": 'No Windows 11 Pro, abra o aplicativo moderno "Fila de Impressão", clique nos três pontinhos "..." no canto superior direito e destaque a opção "Cancelar tudo".',
            },
        ],
    },
    {
        "id": 15,
        "category": "impressoras",
        "title": "Papel preso (atolamento simples)",
        "summary": "A impressora parou no meio do trabalho com luz laranja/vermelha e aviso de papel preso.",
        "shortcuts": [],
        "steps": [
            "Olhe no painel da impressora qual tampa está indicada (tampa frontal ou traseira de acesso ao papel).",
            "Abra apenas essa tampa indicada sem forçar travas ou peças internas.",
            "Segure a folha com as duas mãos e puxe devagar, firme e no sentido natural de saída para não rasgar pedaços dentro da máquina.",
        ],
        "validation": "Feche a tampa: o alerta some do visor e a luz indicadora volta a ficar verde.",
        "prints": [
            {
                "scope": "geral",
                "file": "15_papel_preso_impressora",
                "label": "Foto real (Geral)",
                "captureGuide": "Tire foto da impressora padrão do setor com a tampa de acesso ao papel aberta e seta vermelha indicando a direção correta de puxar a folha devagar.",
            }
        ],
    },
    {
        "id": 16,
        "category": "impressoras",
        "title": "Impressão cortada ou página em branco",
        "summary": "O documento sai com as bordas cortadas, fora de escala ou soltando folhas em branco.",
        "shortcuts": ["Ctrl + P"],
        "steps": [
            "Na tela de impressão, clique em Mais definições ou Propriedades da impressora e troque o papel de Carta (Letter) para A4.",
            "Confirme a orientação correta do documento: Retrato (em pé) ou Paisagem (deitado).",
            'Marque a opção "Ajustar à página" ou "Ajustar à área imprimível" e confira o desenho na pré-visualização.',
        ],
        "validation": "A pré-visualização mostra todo o texto e tabelas inteiros dentro das margens.",
        "prints": [
            {
                "scope": "geral",
                "file": "16_imprimir_a4_ajustar",
                "label": "Prévia de Impressão (Geral)",
                "captureGuide": 'Capture a tela de impressão (Ctrl + P) expandida em "Mais definições", com setas vermelhas em "Tamanho do papel: A4", "Layout: Retrato/Paisagem" e "Escala: Ajustar à área imprimível".',
            }
        ],
    },
    # 5. SISTEMA OPERACIONAL (WINDOWS) E APLICATIVOS
    {
        "id": 17,
        "category": "windows",
        "title": "Computador lento ou travando",
        "summary": "Sistema demorando para abrir cliques, abas lentas ou travamentos frequentes.",
        "shortcuts": [],
        "steps": [
            "Feche abas que não está usando no navegador (elas consomem muita memória RAM).",
            "Salve seus documentos abertos, clique no Menu Iniciar > Ligar/Desligar e escolha REINICIAR.",
            'Atenção: não use "Desligar", pois a Inicialização Rápida do Windows preserva a sessão travada em memória.',
        ],
        "validation": "O computador reinicia do zero, o tempo de atividade zera e o sistema volta fluido.",
        "prints": [
            {
                "scope": "win10",
                "file": "17_reiniciar_win10",
                "label": "Windows 10 Pro",
                "captureGuide": 'No Windows 10 Pro, abra o Menu Iniciar > botão Ligar/Desligar e marque com círculo verde "Reiniciar" e um X vermelho em "Desligar".',
            },
            {
                "scope": "win11",
                "file": "17_reiniciar_win11",
                "label": "Windows 11 Pro",
                "captureGuide": 'No Windows 11 Pro, abra o Menu Iniciar centralizado > botão Ligar/Desligar no canto inferior direito e destaque "Reiniciar" com círculo verde.',
            },
        ],
    },
    {
        "id": 18,
        "category": "windows",
        "title": 'Programa congelou ("Não está respondendo")',
        "summary": "Um aplicativo travou na tela e não fecha clicando no X do canto superior.",
        "shortcuts": ["Ctrl + Shift + Esc"],
        "steps": [
            "Pressione Ctrl + Shift + Esc juntas para abrir o Gerenciador de Tarefas.",
            'Clique uma vez sobre o aplicativo travado na lista de "Aplicativos".',
            'Clique no botão "Finalizar tarefa" e aguarde fechar; depois abra o programa novamente.',
        ],
        "validation": "O aplicativo travado fecha imediatamente e reabre funcionando normalmente.",
        "prints": [
            {
                "scope": "win10",
                "file": "18_gerenciador_tarefas_win10",
                "label": "Windows 10 Pro",
                "captureGuide": 'No Windows 10 Pro, abra o Gerenciador de Tarefas (Ctrl + Shift + Esc), selecione um aplicativo na aba Processos e aponte seta vermelha para "Finalizar tarefa" no canto inferior direito.',
            },
            {
                "scope": "win11",
                "file": "18_gerenciador_tarefas_win11",
                "label": "Windows 11 Pro",
                "captureGuide": 'No Windows 11 Pro, abra o novo Gerenciador de Tarefas (Ctrl + Shift + Esc), selecione um aplicativo em Processos e aponte seta vermelha para "Finalizar tarefa" na barra superior direita.',
            },
        ],
    },
    {
        "id": 19,
        "category": "windows",
        "title": "Sem espaço em disco / erro ao salvar",
        "summary": "O disco C: aparece vermelho ou o Windows avisa que não há espaço livre.",
        "shortcuts": ["Win + E"],
        "steps": [
            'Clique com o botão direito na Lixeira na Área de Trabalho e escolha "Esvaziar Lixeira".',
            "Aperte Win + E para abrir o Explorador de Arquivos e entre na pasta Downloads.",
            "Apague instaladores antigos (.exe, .msi) e arquivos duplicados que você não precisa mais (depois esvazie a Lixeira de novo).",
        ],
        "validation": 'A barra do disco C: em "Este Computador" sai do vermelho e volta a ficar azul.',
        "prints": [
            {
                "scope": "win10",
                "file": "19_espaco_disco_win10",
                "label": "Windows 10 Pro",
                "captureGuide": 'No Windows 10 Pro, abra o Explorador de Arquivos em "Este Computador" destacando a barra do Disco Local (C:) e a pasta "Downloads" na coluna esquerda.',
            },
            {
                "scope": "win11",
                "file": "19_espaco_disco_win11",
                "label": "Windows 11 Pro",
                "captureGuide": 'No Windows 11 Pro, abra o Explorador de Arquivos (com abas) em "Este Computador", destacando a barra do Disco Local (C:) e a pasta "Downloads" no painel esquerdo.',
            },
        ],
    },
    {
        "id": 20,
        "category": "windows",
        "title": "Planilha ou documento não deixa editar",
        "summary": "Arquivo do Word ou Excel abre travado ou mostra aviso de Somente Leitura.",
        "shortcuts": [],
        "steps": [
            'Olhe na faixa amarela no topo do Word/Excel (Modo de Exibição Protegido) e clique no botão "Habilitar Edição".',
            "Se o arquivo estiver em pasta de rede, pergunte se algum colega está com ele aberto (isso trava em Somente Leitura).",
            'Se der erro ao salvar, use "Salvar Como" com um nome mais curto e sem caracteres especiais (como / : * ? " < > |).',
        ],
        "validation": "O cursor aparece no documento permitindo digitar e salvar normalmente.",
        "prints": [
            {
                "scope": "geral",
                "file": "20_habilitar_edicao_office",
                "label": "Word / Excel (Geral)",
                "captureGuide": 'Capture o topo de uma planilha Excel ou documento Word baixado exibindo a barra amarela "MODO DE EXIBIÇÃO PROTEGIDO" com seta vermelha apontando para o botão "Habilitar Edição".',
            }
        ],
    },
    # 6. CONTAS, SENHAS, E-MAIL E ARQUIVOS
    {
        "id": 21,
        "category": "contas",
        "title": "Erro de senha / conta não entra",
        "summary": "O sistema recusa a senha e você quer evitar bloquear a conta por excesso de tentativas.",
        "shortcuts": ["Caps Lock", "Num Lock"],
        "steps": [
            "Antes de tentar de novo, olhe as luzes de Caps Lock e Num Lock no teclado e confirme o idioma PT-BR ABNT2.",
            "Abra o Bloco de Notas (sem ninguém olhando sua tela) e digite a senha para ver se alguma tecla está falhando ou saindo trocada.",
            'Se ainda não entrar, use o link "Esqueci minha senha" ou o portal de autoatendimento (evite errar mais de 3 vezes).',
        ],
        "validation": "O login é concluído com sucesso sem erro de credencial.",
        "prints": [
            {
                "scope": "geral",
                "file": "21_erro_senha_teclado",
                "label": "Tela de Login / Dica (Geral)",
                "captureGuide": 'Tire print do campo de senha destacando o ícone de "olhinho" (revelar senha) e o aviso de "Caps Lock ativado", além do link "Esqueci minha senha".',
            }
        ],
    },
    {
        "id": 22,
        "category": "contas",
        "title": "E-mail não chega ou não envia",
        "summary": "Mensagens somem, não entram na caixa de entrada ou falham ao clicar em Enviar.",
        "shortcuts": [],
        "steps": [
            "Verifique as pastas Spam, Lixo Eletrônico e Outros na lateral do seu e-mail.",
            "Olhe a barra de armazenamento para ver se a caixa postal bateu 100%: esvazie Itens Excluídos e apague e-mails antigos com anexos grandes.",
            "Confira o tamanho do anexo que está tentando enviar (o limite padrão costuma ser de 20 MB a 25 MB).",
        ],
        "validation": "As mensagens pendentes voltam a entrar e sair normalmente da caixa.",
        "prints": [
            {
                "scope": "geral",
                "file": "22_email_cota_spam",
                "label": "Webmail / Outlook / Zimbra (Geral)",
                "captureGuide": 'Capture a barra lateral do cliente de e-mail usado na empresa (Outlook, Gmail ou Zimbra) destacando "Spam / Lixo Eletrônico", "Itens Excluídos" e o indicador de cota/espaço usado.',
            }
        ],
    },
    {
        "id": 23,
        "category": "contas",
        "title": 'Arquivo "sumiu" após baixar ou salvar',
        "summary": "Você baixou um PDF ou salvou um documento, mas não encontra onde ele foi parar.",
        "shortcuts": ["Ctrl + J", "Win + E"],
        "steps": [
            'No navegador, aperte Ctrl + J para ver a lista de arquivos baixados e clique em "Mostrar na pasta".',
            'Confira também a pasta Downloads, a aba "Recentes" dentro do Word/Excel e a Lixeira do Windows.',
            "Olhe o ícone de nuvem (OneDrive ou Google Drive) perto do relógio para conferir se a sincronização está pausada ou com erro.",
        ],
        "validation": "O arquivo é localizado na pasta correta e aparece com status sincronizado.",
        "prints": [
            {
                "scope": "win10",
                "file": "23_onedrive_downloads_win10",
                "label": "Windows 10 Pro",
                "captureGuide": 'No Windows 10 Pro, capture a bandeja do sistema (seta ^ perto do relógio) com o ícone do OneDrive/Google Drive destacado em vermelho e o status "Atualizado".',
            },
            {
                "scope": "win11",
                "file": "23_onedrive_downloads_win11",
                "label": "Windows 11 Pro",
                "captureGuide": 'No Windows 11 Pro, capture a área de ícones ocultos perto do relógio mostrando o ícone do OneDrive/Google Drive com destaque vermelho no status de sincronização.',
            },
        ],
    },
]
