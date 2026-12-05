"""Testes unitários para o módulo CalculadoraEmprestimo seguindo o padrão AAA."""

import pytest

from calculadora_emprestimo import (
    CalculadoraEmprestimo,
    PerfilUsuario,
    RegraNegocioException,
)


@pytest.fixture
def calculadora() -> CalculadoraEmprestimo:
    """Instância padrão da calculadora para os testes."""
    return CalculadoraEmprestimo()


# =====================================================================
# RF01 — Elegibilidade e Prazo de Empréstimo
# =====================================================================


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