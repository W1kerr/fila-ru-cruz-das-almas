# Fila do RU de Cruz das Almas

Projeto final do tema 2: simulação da fila do almoço do Restaurante Universitário (RU) do campus Cruz das Almas da UFRB.

## Sobre o problema

O RU de Cruz das Almas tem 3 ilhas de distribuição. Desde maio de 2025 a UFRB trabalha com cotas diárias por refeição, separadas em parcial e integral. No almoço são 770 refeições parciais e 170 integrais. Quando a cota de um tipo acaba, quem ainda está na fila daquele tipo não é atendido.

A ideia do programa foi simular isso: ler as chegadas dos estudantes, colocar cada um na fila de uma ilha, atender na ordem e ver quem fica sem almoço e a partir de que horário isso acontece.

## Como rodar

Instalar o que precisa:

```
pip install -r requirements.txt
```

Rodar o programa (dentro da pasta do projeto):

```
python project.py dados/chegadas_almoco_ficticio.csv
```

Se rodar só `python project.py`, ele usa esse mesmo arquivo de chegadas por padrão.

Rodar os testes:

```
pytest -v test_project.py
```

## Arquivos

- `project.py`: o programa.
- `test_project.py`: os testes com pytest.
- `requirements.txt`: dependências (só o pytest, o programa em si usa apenas bibliotecas padrão do Python).
- `dados/cotas_diarias.csv`: cotas por refeição e tipo (dado real, nota da UFRB de maio/2025).
- `dados/funcionamento.csv`: horário e preço de cada refeição (dado real, horários da PROPAAE de 2023 e preços de 2025).
- `dados/chegadas_almoco_ficticio.csv`: 1000 chegadas no almoço (dado fictício, sem dado pessoal).

Quando o programa roda, ele cria o arquivo `dados/nao_atendidos.csv` com a lista de quem ficou sem refeição.

## Como funciona

Usei fila, já que é uma fila de restaurante: quem chega primeiro é atendido primeiro (FIFO). Cada ilha tem sua própria fila, feita com `deque`, do módulo `collections`. Escolhi `deque` em vez de lista porque tirar o primeiro elemento com `popleft()` é rápido mesmo com a fila grande, já na lista o `pop(0)` tem que mover todos os outros elementos.

Passo a passo:

1. Lê os três arquivos CSV (separados por `;`). Campo vazio é tratado como dado não disponível: cota vazia vira 0, horário ou preço vazio aparece como "não informado" e chegada com campo faltando é ignorada com um aviso.
2. Distribui os estudantes nas 3 ilhas em revezamento, na ordem de chegada (1º na ilha 1, 2º na ilha 2, 3º na ilha 3, 4º de volta na ilha 1...).
3. Simula o atendimento em rodadas. Em cada rodada, cada ilha tira o primeiro da sua fila. Se ainda tem cota do tipo dele, ele é atendido e a cota diminui 1. Se não tem, ele vai para a lista de não atendidos.
4. Mostra o relatório e salva os não atendidos.

Tirar alguém de uma fila vazia gera um `IndexError` ("A fila está vazia"), e se o arquivo de chegadas não existir o programa mostra uma mensagem de erro em vez de travar.

## Resultado com os dados do tema

- Chegaram 1000 estudantes: 822 parciais e 178 integrais.
- Foram atendidos 940 (770 parciais e 170 integrais), ou seja, as duas cotas foram usadas inteiras.
- Ficaram sem almoço 60 estudantes: 52 parciais e 8 integrais.
- A cota parcial acabou para quem chegou a partir de 12:53 e a integral a partir de 13:02.
- As ilhas atenderam 313, 314 e 313 estudantes.
- Valor pago pelos atendidos: R$ 1880,00 (940 x R$ 2,00).

## Níveis de resultado (planejado x realizado)

### Bom resultado (o mínimo)

- [x] Ler os arquivos do tema
- [x] Uma fila (`deque`) por ilha
- [x] Atender o primeiro de cada ilha a cada ciclo e descontar da cota
- [x] Mandar para a lista de não atendidos quem chega quando a cota do tipo já acabou
- [x] Mostrar quantos foram atendidos e quantos não

### Resultado melhor

- [x] Tratar campos vazios nos arquivos sem o programa quebrar
- [x] Tratar arquivo inexistente e fila vazia
- [x] Relatório separado por tipo (parcial e integral) e por ilha
- [x] Mostrar o horário a partir do qual cada cota acabou
- [x] Mostrar horário de funcionamento, preço e valor pago
- [x] Salvar os não atendidos em um arquivo CSV
- [x] Testes com pytest, incluindo os casos de erro

### Resultado ótimo

- [ ] Simular o tempo de verdade, minuto a minuto, com cada estudante entrando na fila só no horário dele e cada ilha atendendo uma quantidade de pessoas por minuto
- [ ] Calcular o tempo de espera de cada estudante e ver quem ainda estava na fila quando o RU fecha (13:30)
- [ ] Colocar cada estudante na ilha com a fila mais curta em vez do revezamento
- [ ] Simular também o café e o jantar
- [ ] Gráfico de atendidos e não atendidos por horário

O bom e o melhor foram feitos completos. O ótimo ficou como planejado e não foi feito, principalmente a parte do tempo real, porque exigiria saber quantas pessoas cada ilha atende por minuto, e esse dado não tem nos arquivos do tema. Com os dados que temos, o resultado de quem fica sem almoço não muda, já que a ordem de atendimento continua sendo a ordem de chegada.

## Fontes

- UFRB/PROPAAE. Restaurante Universitário – Cruz das Almas. https://www.ufrb.edu.br/propaae/restaurante-universitario-cruz-das-almas
- Voz da Bahia (19/05/2025). UFRB amplia oferta de refeições no RU de Cruz das Almas após negociações com estudantes. https://vozdabahia.com.br/ufrb-amplia-oferta-de-refeicoes-no-ru-de-cruz-das-almas-apos-negociacoes-com-estudantes/
