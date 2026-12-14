import os
import sys
from collections import deque

import pytest

from project import (
    ler_csv,
    carregar_cotas,
    carregar_funcionamento,
    carregar_chegadas,
    distribuir_nas_ilhas,
    tirar_da_fila,
    tem_alguem_na_fila,
    simular_atendimento,
    contar_por_tipo,
    contar_por_ilha,
    horario_em_que_a_cota_acabou,
    salvar_nao_atendidos,
    main,
)

PASTA_DO_PROJETO = os.path.dirname(os.path.abspath(__file__))


def criar_arquivo(pasta, nome, texto):
    caminho = os.path.join(pasta, nome)
    with open(caminho, "w", encoding="utf-8") as arq:
        arq.write(texto)
    return caminho


def criar_estudante(codigo, tipo, horario="11:00"):
    return {"horario": horario, "codigo": codigo, "tipo": tipo}


def test_ler_csv_pula_cabecalho_e_linha_vazia(tmp_path):
    caminho = criar_arquivo(tmp_path, "teste.csv", "a;b;c\n1;2;3\n\n4;5;6\n")
    assert ler_csv(caminho) == [["1", "2", "3"], ["4", "5", "6"]]


def test_ler_arquivo_inexistente():
    with pytest.raises(FileNotFoundError):
        ler_csv("dados/esse_arquivo_nao_existe.csv")


def test_carregar_cotas_do_almoco(tmp_path):
    texto = "refeicao;tipo;cota_dia\ncafe;parcial;190\nalmoco;parcial;770\nalmoco;integral;170\n"
    caminho = criar_arquivo(tmp_path, "cotas.csv", texto)
    assert carregar_cotas(caminho, "almoco") == {"parcial": 770, "integral": 170}


def test_carregar_cotas_com_campo_vazio(tmp_path):
    texto = "refeicao;tipo;cota_dia\nalmoco;parcial;770\nalmoco;integral;\n"
    caminho = criar_arquivo(tmp_path, "cotas.csv", texto)
    assert carregar_cotas(caminho, "almoco") == {"parcial": 770, "integral": 0}


def test_carregar_funcionamento_normal(tmp_path):
    texto = "refeicao;inicio;fim;preco_estudante\nalmoco;11:00;13:30;2.00\n"
    caminho = criar_arquivo(tmp_path, "func.csv", texto)
    funcionamento = carregar_funcionamento(caminho, "almoco")
    assert funcionamento["inicio"] == "11:00"
    assert funcionamento["fim"] == "13:30"
    assert funcionamento["preco"] == 2.0


def test_carregar_funcionamento_com_campos_vazios(tmp_path):
    texto = "refeicao;inicio;fim;preco_estudante\nalmoco;11:00;;\n"
    caminho = criar_arquivo(tmp_path, "func.csv", texto)
    funcionamento = carregar_funcionamento(caminho, "almoco")
    assert funcionamento["fim"] == "não informado"
    assert funcionamento["preco"] is None


def test_carregar_chegadas_ignora_registro_incompleto(tmp_path):
    texto = "horario_chegada;codigo_estudante;tipo\n11:00;E0001;parcial\n11:01;;integral\n11:02;E0003;integral\n"
    caminho = criar_arquivo(tmp_path, "chegadas.csv", texto)
    estudantes = carregar_chegadas(caminho)
    assert len(estudantes) == 2
    assert estudantes[1]["codigo"] == "E0003"


def test_distribuir_nas_ilhas_em_revezamento():
    estudantes = []
    for codigo in ["A", "B", "C", "D", "E", "F", "G"]:
        estudantes.append(criar_estudante(codigo, "parcial"))
    ilhas = distribuir_nas_ilhas(estudantes, 3)
    codigos = []
    for fila in ilhas:
        codigos.append([e["codigo"] for e in fila])
    assert codigos == [["A", "D", "G"], ["B", "E"], ["C", "F"]]


def test_tirar_da_fila_respeita_a_ordem():
    fila = deque(["primeiro", "segundo"])
    assert tirar_da_fila(fila) == "primeiro"
    assert tirar_da_fila(fila) == "segundo"


def test_tirar_da_fila_vazia():
    with pytest.raises(IndexError):
        tirar_da_fila(deque())


def test_tem_alguem_na_fila():
    assert tem_alguem_na_fila([deque(), deque(["A"]), deque()]) is True
    assert tem_alguem_na_fila([deque(), deque(), deque()]) is False


def test_simular_atendimento_exemplo_pequeno():
    tipos = ["parcial", "integral", "parcial", "parcial", "integral", "parcial", "parcial"]
    estudantes = []
    for codigo, tipo in zip(["A", "B", "C", "D", "E", "F", "G"], tipos):
        estudantes.append(criar_estudante(codigo, tipo))
    ilhas = distribuir_nas_ilhas(estudantes, 3)
    cotas = {"parcial": 3, "integral": 1}

    atendidos, nao_atendidos, cota_restante = simular_atendimento(ilhas, cotas)

    assert [e["codigo"] for e in atendidos] == ["A", "B", "C", "D"]
    assert [e["codigo"] for e in nao_atendidos] == ["E", "F", "G"]
    assert cota_restante == {"parcial": 0, "integral": 0}
    assert cotas == {"parcial": 3, "integral": 1}


def test_simular_atendimento_com_tipo_desconhecido():
    ilhas = [deque([criar_estudante("X", "especial")])]
    atendidos, nao_atendidos, cota_restante = simular_atendimento(ilhas, {"parcial": 5})
    assert atendidos == []
    assert len(nao_atendidos) == 1


def test_simular_atendimento_sem_ninguem():
    atendidos, nao_atendidos, cota_restante = simular_atendimento([deque(), deque()], {"parcial": 5})
    assert atendidos == []
    assert nao_atendidos == []
    assert cota_restante == {"parcial": 5}


def test_contar_por_tipo():
    lista = [criar_estudante("A", "parcial"), criar_estudante("B", "integral"),
             criar_estudante("C", "parcial")]
    assert contar_por_tipo(lista) == {"parcial": 2, "integral": 1}
    assert contar_por_tipo([]) == {}


def test_contar_por_ilha():
    atendidos = [{"ilha": 1}, {"ilha": 3}, {"ilha": 1}]
    assert contar_por_ilha(atendidos, 3) == [2, 0, 1]


def test_horario_em_que_a_cota_acabou():
    nao_atendidos = [criar_estudante("A", "parcial", "13:00"),
                     criar_estudante("B", "parcial", "12:53"),
                     criar_estudante("C", "integral", "13:10")]
    assert horario_em_que_a_cota_acabou(nao_atendidos, "parcial") == "12:53"
    assert horario_em_que_a_cota_acabou(nao_atendidos, "integral") == "13:10"
    assert horario_em_que_a_cota_acabou([], "parcial") is None


def test_salvar_nao_atendidos(tmp_path):
    caminho = os.path.join(tmp_path, "saida.csv")
    salvar_nao_atendidos([criar_estudante("E0853", "parcial", "12:53")], caminho)
    with open(caminho, encoding="utf-8") as arq:
        linhas = arq.read().splitlines()
    assert linhas == ["horario_chegada;codigo_estudante;tipo", "12:53;E0853;parcial"]


def test_main_com_os_dados_reais(monkeypatch, capsys):
    monkeypatch.chdir(PASTA_DO_PROJETO)
    monkeypatch.setattr(sys, "argv", ["project.py", "dados/chegadas_almoco_ficticio.csv"])
    main()
    saida = capsys.readouterr().out
    assert "Atendidos: 940" in saida
    assert "Não atendidos: 60" in saida
    assert os.path.exists(os.path.join(PASTA_DO_PROJETO, "dados", "nao_atendidos.csv"))


def test_main_com_arquivo_inexistente(monkeypatch, capsys):
    monkeypatch.chdir(PASTA_DO_PROJETO)
    monkeypatch.setattr(sys, "argv", ["project.py", "dados/nao_existe.csv"])
    main()
    saida = capsys.readouterr().out
    assert "arquivo não encontrado" in saida
