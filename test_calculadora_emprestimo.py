"""Testes unitários para o módulo CalculadoraEmprestimo seguindo o padrão AAA."""
import pytest

from calculadora_emprestimo import (
    CalculadoraEmprestimo,
    PerfilUsuario,
    RegraNegocioException,
)


@pytest.fixture(name="calculadora")
def fixture_calculadora() -> CalculadoraEmprestimo:
    """Instância padrão da calculadora para os testes."""
    return CalculadoraEmprestimo()



# RF01

@pytest.mark.parametrize(
    "perfil, livros_atuais, livros_solicitados, prazo_esperado",
    [
        (PerfilUsuario.GRADUACAO, 0, 1, 15),
        (PerfilUsuario.GRADUACAO, 2, 1, 15),
        (PerfilUsuario.POS_GRADUACAO, 0, 5, 30),
        (PerfilUsuario.PROFESSOR, 5, 5, 45),
    ],
)
def test_validar_emprestimo_aprovado_dentro_do_limite(
    calculadora: CalculadoraEmprestimo,
    perfil: PerfilUsuario,
    livros_atuais: int,
    livros_solicitados: int,
    prazo_esperado: int,
) -> None:
    """Deve aprovar empréstimo e retornar o prazo correto quando elegível."""
    # Arrange
    possui_pendencia = False

    # Act
    prazo = calculadora.validar_emprestimo(
        perfil, livros_atuais, livros_solicitados, possui_pendencia
    )

    # Assert
    assert prazo == prazo_esperado


def test_validar_emprestimo_recusado_por_pendencia(
    calculadora: CalculadoraEmprestimo,
) -> None:
    """Deve lançar RegraNegocioException quando o usuário possuir pendência."""
    # Arrange
    perfil = PerfilUsuario.GRADUACAO
    livros_atuais = 0
    livros_solicitados = 1
    possui_pendencia = True

    # Act & Assert
    with pytest.raises(RegraNegocioException):
        calculadora.validar_emprestimo(
            perfil, livros_atuais, livros_solicitados, possui_pendencia
        )


@pytest.mark.parametrize(
    "perfil, livros_atuais, livros_solicitados",
    [
        (PerfilUsuario.GRADUACAO, 3, 1),
        (PerfilUsuario.POS_GRADUACAO, 4, 2),
        (PerfilUsuario.PROFESSOR, 10, 1),
    ],
)
def test_validar_emprestimo_recusado_por_limite_ultrapassado(
    calculadora: CalculadoraEmprestimo,
    perfil: PerfilUsuario,
    livros_atuais: int,
    livros_solicitados: int,
) -> None:
    """Deve lançar RegraNegocioException quando soma ultrapassar o limite do perfil."""
    # Arrange
    possui_pendencia = False

    # Act & Assert
    with pytest.raises(RegraNegocioException):
        calculadora.validar_emprestimo(
            perfil, livros_atuais, livros_solicitados, possui_pendencia
        )


@pytest.mark.parametrize(
    "perfil, livros_atuais, livros_solicitados",
    [
        (None, 0, 1),
        ("VISITANTE", 0, 1),
        (PerfilUsuario.GRADUACAO, -1, 1),
        (PerfilUsuario.GRADUACAO, 0, 0),
        (PerfilUsuario.GRADUACAO, 0, -2),
    ],
)
def test_validar_emprestimo_entradas_invalidas(
    calculadora: CalculadoraEmprestimo,
    perfil,
    livros_atuais: int,
    livros_solicitados: int,
) -> None:
    """Deve lançar ValueError para perfil nulo/desconhecido ou livros inválidos."""
    # Arrange
    possui_pendencia = False

    # Act & Assert
    with pytest.raises(ValueError):
        calculadora.validar_emprestimo(
            perfil, livros_atuais, livros_solicitados, possui_pendencia
        )



# RF02

@pytest.mark.parametrize(
    "dias_atraso, valor_esperado",
    [
        (0, 0.00),    # Fronteira inferior da isenção
        (3, 0.00),    # Fronteira superior da isenção
        (4, 10.00),   # Início da faixa básica (4 * 2,50)
        (10, 25.00),  # Limite da faixa básica (10 * 2,50)
        (11, 30.00),  # Início da faixa excedente (25,00 + 1 * 5,00)
        (34, 145.00), # Abaixo do teto (25,00 + 24 * 5,00)
        (35, 150.00), # Ponto exato do teto (25,00 + 25 * 5,00)
        (36, 150.00), # Acima do teto (limitado a 150,00)
        (90, 150.00), # Teto para atrasos longos
    ],
)
def test_calcular_multa_faixas_e_valores_limite(
    calculadora: CalculadoraEmprestimo,
    dias_atraso: int,
    valor_esperado: float,
) -> None:
    """Deve calcular corretamente a multa nas fronteiras e aplicar o teto de R$150,00."""
    # Arrange
    perfil = PerfilUsuario.GRADUACAO

    # Act
    multa = calculadora.calcular_multa(dias_atraso, perfil)

    # Assert
    assert multa == pytest.approx(valor_esperado)


@pytest.mark.parametrize(
    "dias_atraso, perfil",
    [
        (-1, PerfilUsuario.PROFESSOR),
        (5, None),
        (5, "ALUNO_EXTERNO"),
    ],
)
def test_calcular_multa_entradas_invalidas(
    calculadora: CalculadoraEmprestimo,
    dias_atraso: int,
    perfil,
) -> None:
    """Deve lançar ValueError para dias negativos ou perfil nulo/desconhecido."""
    # Arrange & Act & Assert
    with pytest.raises(ValueError):
        calculadora.calcular_multa(dias_atraso, perfil)

@pytest.mark.parametrize(
    "perfil, dias_atraso, valor_esperado",
    [
        (PerfilUsuario.POS_GRADUACAO, 5, 12.50),
        (PerfilUsuario.PROFESSOR, 12, 35.00),
    ],
)
def test_calcular_multa_outros_perfis_validos(
    calculadora: CalculadoraEmprestimo,
    perfil: PerfilUsuario,
    dias_atraso: int,
    valor_esperado: float,
) -> None:
    """Deve aplicar o mesmo cálculo de multa para Pós-Graduação e Professor."""
    # Arrange & Act
    multa = calculadora.calcular_multa(dias_atraso, perfil)

    # Assert
    assert multa == pytest.approx(valor_esperado)
