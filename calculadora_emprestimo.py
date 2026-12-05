"""Módulo de regras de negócio para empréstimos e multas da biblioteca."""

from enum import Enum


class RegraNegocioException(Exception):
    """Exceção lançada quando uma regra de negócio impede o empréstimo."""


class PerfilUsuario(Enum):
    """Perfis válidos de usuários da biblioteca universitária."""

    GRADUACAO = "GRADUACAO"
    POS_GRADUACAO = "POS_GRADUACAO"
    PROFESSOR = "PROFESSOR"


class CalculadoraEmprestimo:
    """Gerencia elegibilidade de empréstimos e cálculo de multas por atraso."""

    def validar_emprestimo(
        self,
        perfil: PerfilUsuario,
        livros_atuais: int,
        livros_solicitados: int,
        possui_pendencia: bool,
    ) -> int:
        """Valida elegibilidade do empréstimo e retorna o prazo de devolução."""
        raise NotImplementedError("Método ainda não implementado.")