# ECHO RUN: Fuga do Reator

Um jogo arcade 2D de sobrevivência em arena, feito em HTML, CSS e JavaScript puro.

## Como jogar

Abra `index.html` em um navegador moderno. Não há instalação, dependências externas ou servidor obrigatório.

- **PC:** WASD ou setas para mover; Shift, Espaço ou Q para executar uma arrancada.
- **Celular:** arraste o direcional virtual no lado esquerdo da tela e use o botão de arrancada no lado direito.
- O disparo é automático e mira no inimigo mais próximo.
- Colete fragmentos de energia para subir de nível e escolher melhorias.
- Sobreviva às ondas e derrote o Guardião do Reator, que aparece a cada quatro ondas.

## Recursos

- Canvas 2D com escala para telas de alta densidade.
- Interface adaptável para celular e computador.
- Inimigos com comportamentos distintos, projéteis, partículas e efeitos.
- Melhorias selecionáveis entre ondas de experiência.
- Chefes com barra de vida e padrões de ataque.
- Som sintetizado opcional usando Web Audio.
- Melhor pontuação salva localmente no navegador.
- Sem bibliotecas, imagens remotas ou fontes externas.

## Estrutura

```
.
├── index.html
└── README.md
```

## Limites do protótipo

O jogo é um projeto de demonstração em arquivo único. O progresso e a melhor pontuação ficam no armazenamento local do navegador; não há conta, placar online ou salvamento em nuvem.
