# Teleprompter Audiovisual

Aplicativo desktop de teleprompter desenvolvido em Python para gravações de vídeos e produções audiovisuais. Permite exibir e rolar roteiros com fluidez, ajustar velocidade e tamanho de fonte em tempo real e espelhar a exibição para setups com vidro refletor.

## Funcionalidades

* **Controle de rolagem:** Play/Pause, retorno rápido ao topo e ajuste de velocidade em tempo real.
* **Leitura confortável:** alteração de tamanho da fonte, margens laterais e linha guia de referência na tela.
* **Espelhamento (Mirror):** inversão horizontal e vertical para uso com vidro refletor de teleprompter.
* **Gerenciamento de roteiros:** abertura de arquivos `.txt` e modo de edição direta na aplicação.
* **Modo estúdio/janela:** alternância para tela cheia (`F11`) e opção de manter a janela sempre no topo.

## Estrutura do projeto

```text
teleprompter/
├── assets/
│   └── logo.png      # Logotipo da aplicação
├── main.py           # Ponto de entrada
├── engine.py         # Estado, rolagem e transformações de texto
├── storage.py        # Leitura e gravação de roteiros (.txt)
└── ui.py             # Interface gráfica e atalhos
