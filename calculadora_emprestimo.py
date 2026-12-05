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

    _REGRAS_PERFIL = {
        PerfilUsuario.GRADUACAO: {"limite": 3, "prazo": 15},
        PerfilUsuario.POS_GRADUACAO: {"limite": 5, "prazo": 30},
        PerfilUsuario.PROFESSOR: {"limite": 10, "prazo": 45},
    }

    _DIAS_ISENCAO = 3
    _DIAS_FAIXA_BASICA = 10
    _VALOR_DIA_BASICO = 2.50
    _VALOR_DIA_EXCEDENTE = 5.00
    _TETO_MULTA = 150.00

    @classmethod
    def _validar_perfil(cls, perfil: PerfilUsuario) -> None:
        if not isinstance(perfil, PerfilUsuario) or perfil not in cls._REGRAS_PERFIL:
            raise ValueError("Perfil de usuário nulo ou desconhecido.")

    def validar_emprestimo(
        self,
        perfil: PerfilUsuario,
        livros_atuais: int,
        livros_solicitados: int,
        possui_pendencia: bool,
    ) -> int:
        """Valida elegibilidade do empréstimo e retorna o prazo de devolução em dias."""
        self._validar_perfil(perfil)

        if livros_atuais < 0 or livros_solicitados <= 0:
            raise ValueError("Quantidade de livros inválida.")

        if possui_pendencia:
            raise RegraNegocioException(
                "Empréstimo recusado: usuário possui pendência financeira ou atraso."
            )

        regra = self._REGRAS_PERFIL[perfil]
        if livros_atuais + livros_solicitados > regra["limite"]:
            raise RegraNegocioException(
                "Empréstimo recusado: limite de livros do perfil ultrapassado."
            )

        return regra["prazo"]

    def calcular_multa(self, dias_atraso: int, perfil: PerfilUsuario) -> float:
        """Calcula o valor da multa por atraso respeitando isenção, faixas e teto."""
        self._validar_perfil(perfil)

        if dias_atraso < 0:
            raise ValueError("Quantidade de dias de atraso não pode ser negativa.")

        if dias_atraso <= self._DIAS_ISENCAO:
            return 0.0

        if dias_atraso <= self._DIAS_FAIXA_BASICA:
            multa = dias_atraso * self._VALOR_DIA_BASICO
        else:
            dias_excedentes = dias_atraso - self._DIAS_FAIXA_BASICA
            multa = (
                self._DIAS_FAIXA_BASICA * self._VALOR_DIA_BASICO
                + dias_excedentes * self._VALOR_DIA_EXCEDENTE
            )

        return min(multa, self._TETO_MULTA)
