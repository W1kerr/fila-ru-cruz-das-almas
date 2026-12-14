import sys
from collections import deque

NUMERO_DE_ILHAS = 3
REFEICAO = "almoco"
ARQUIVO_COTAS = "dados/cotas_diarias.csv"
ARQUIVO_FUNCIONAMENTO = "dados/funcionamento.csv"
ARQUIVO_CHEGADAS = "dados/chegadas_almoco_ficticio.csv"


def ler_csv(nome_arquivo):
    linhas = []
    with open(nome_arquivo, encoding="utf-8") as arq:
        next(arq)
        for linha in arq:
            linha = linha.strip()
            if linha != "":
                campos = linha.split(";")
                linhas.append(campos)
    return linhas


def carregar_cotas(nome_arquivo, refeicao):
    cotas = {}
    for campos in ler_csv(nome_arquivo):
        refeicao_lida = campos[0]
        tipo = campos[1]
        cota = campos[2]
        if refeicao_lida == refeicao:
            if cota == "":
                print("Aviso: cota de", tipo, "não informada. Considerando 0.")
                cotas[tipo] = 0
            else:
                cotas[tipo] = int(cota)
    return cotas


def carregar_funcionamento(nome_arquivo, refeicao):
    funcionamento = {
        "inicio": "não informado",
        "fim": "não informado",
        "preco": None,
    }
    for campos in ler_csv(nome_arquivo):
        refeicao_lida = campos[0]
        inicio = campos[1]
        fim = campos[2]
        preco = campos[3]
        if refeicao_lida == refeicao:
            if inicio != "":
                funcionamento["inicio"] = inicio
            if fim != "":
                funcionamento["fim"] = fim
            if preco != "":
                funcionamento["preco"] = float(preco)
    return funcionamento


def carregar_chegadas(nome_arquivo):
    estudantes = []
    for campos in ler_csv(nome_arquivo):
        horario = campos[0]
        codigo = campos[1]
        tipo = campos[2]
        if horario == "" or codigo == "" or tipo == "":
            print("Aviso: registro incompleto ignorado:", campos)
        else:
            estudante = {"horario": horario, "codigo": codigo, "tipo": tipo}
            estudantes.append(estudante)
    return estudantes


def distribuir_nas_ilhas(estudantes, numero_de_ilhas):
    ilhas = []
    for i in range(numero_de_ilhas):
        ilhas.append(deque())

    posicao = 0
    for estudante in estudantes:
        ilha_escolhida = posicao % numero_de_ilhas
        ilhas[ilha_escolhida].append(estudante)
        posicao = posicao + 1
    return ilhas


def tirar_da_fila(fila):
    if len(fila) == 0:
        raise IndexError("A fila está vazia")
    return fila.popleft()


def tem_alguem_na_fila(ilhas):
    for fila in ilhas:
        if len(fila) > 0:
            return True
    return False


def simular_atendimento(ilhas, cotas):
    cota_restante = cotas.copy()
    atendidos = []
    nao_atendidos = []

    while tem_alguem_na_fila(ilhas):
        for numero_da_ilha in range(len(ilhas)):
            fila = ilhas[numero_da_ilha]
            if len(fila) > 0:
                estudante = tirar_da_fila(fila)
                tipo = estudante["tipo"]
                if tipo in cota_restante and cota_restante[tipo] > 0:
                    cota_restante[tipo] = cota_restante[tipo] - 1
                    estudante["ilha"] = numero_da_ilha + 1
                    atendidos.append(estudante)
                else:
                    nao_atendidos.append(estudante)

    return atendidos, nao_atendidos, cota_restante


def contar_por_tipo(lista_de_estudantes):
    contagem = {}
    for estudante in lista_de_estudantes:
        tipo = estudante["tipo"]
        if tipo in contagem:
            contagem[tipo] = contagem[tipo] + 1
        else:
            contagem[tipo] = 1
    return contagem


def contar_por_ilha(atendidos, numero_de_ilhas):
    contagem = [0] * numero_de_ilhas
    for estudante in atendidos:
        indice = estudante["ilha"] - 1
        contagem[indice] = contagem[indice] + 1
    return contagem


def horario_em_que_a_cota_acabou(nao_atendidos, tipo):
    primeiro_horario = None
    for estudante in nao_atendidos:
        if estudante["tipo"] == tipo:
            if primeiro_horario is None or estudante["horario"] < primeiro_horario:
                primeiro_horario = estudante["horario"]
    return primeiro_horario


def salvar_nao_atendidos(nao_atendidos, nome_arquivo):
    with open(nome_arquivo, "w", encoding="utf-8") as arq:
        arq.write("horario_chegada;codigo_estudante;tipo\n")
        for estudante in nao_atendidos:
            campos = [estudante["horario"], estudante["codigo"], estudante["tipo"]]
            arq.write(";".join(campos) + "\n")


def mostrar_relatorio(funcionamento, cotas, estudantes,
                      atendidos, nao_atendidos, cota_restante):
    print("==================================================")
    print("  SIMULAÇÃO DA FILA DO RU - CRUZ DAS ALMAS")
    print("==================================================")
    print("Horário:", funcionamento["inicio"], "às", funcionamento["fim"])
    if funcionamento["preco"] is None:
        print("Preço para estudante: não informado")
    else:
        print("Preço para estudante: R$", format(funcionamento["preco"], ".2f"))

    procura = contar_por_tipo(estudantes)
    servidos = contar_por_tipo(atendidos)
    sem_refeicao = contar_por_tipo(nao_atendidos)

    print()
    print("Estudantes que chegaram:", len(estudantes))
    print("Atendidos:", len(atendidos))
    print("Não atendidos:", len(nao_atendidos))

    for tipo in cotas:
        print()
        print("Tipo", tipo)
        print("  procura:", procura.get(tipo, 0))
        print("  cota:", cotas[tipo])
        print("  atendidos:", servidos.get(tipo, 0))
        print("  não atendidos:", sem_refeicao.get(tipo, 0))
        print("  sobrou de cota:", cota_restante[tipo])
        horario = horario_em_que_a_cota_acabou(nao_atendidos, tipo)
        if horario is not None:
            print("  a cota acabou para quem chegou a partir de", horario)

    print()
    por_ilha = contar_por_ilha(atendidos, NUMERO_DE_ILHAS)
    for i in range(NUMERO_DE_ILHAS):
        print("Ilha", i + 1, "atendeu", por_ilha[i], "estudantes")

    if funcionamento["preco"] is not None:
        total = len(atendidos) * funcionamento["preco"]
        print()
        print("Valor pago pelos atendidos: R$", format(total, ".2f"))


def main():
    if len(sys.argv) > 1:
        arquivo_chegadas = sys.argv[1]
    else:
        arquivo_chegadas = ARQUIVO_CHEGADAS

    try:
        cotas = carregar_cotas(ARQUIVO_COTAS, REFEICAO)
        funcionamento = carregar_funcionamento(ARQUIVO_FUNCIONAMENTO, REFEICAO)
        estudantes = carregar_chegadas(arquivo_chegadas)
    except FileNotFoundError as erro:
        print("Erro: arquivo não encontrado:", erro.filename)
        return

    ilhas = distribuir_nas_ilhas(estudantes, NUMERO_DE_ILHAS)
    atendidos, nao_atendidos, cota_restante = simular_atendimento(ilhas, cotas)

    mostrar_relatorio(funcionamento, cotas, estudantes,
                      atendidos, nao_atendidos, cota_restante)
    salvar_nao_atendidos(nao_atendidos, "dados/nao_atendidos.csv")
    print()
    print("Lista de não atendidos salva em dados/nao_atendidos.csv")


if __name__ == "__main__":
    main()
