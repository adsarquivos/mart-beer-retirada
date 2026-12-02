"""Regras de negócio da Mart Beer, separadas das rotas para facilitar os testes."""
from datetime import date, datetime, timedelta

# Horário de funcionamento: seg–sáb 9h às 21h | dom 9h às 18h
# weekday(): 0 = segunda ... 6 = domingo
HORARIO = {d: (9, 21) for d in range(6)}
HORARIO[6] = (9, 18)

ANTECEDENCIA_MINIMA = timedelta(minutes=30)   # tempo para a equipe separar o pedido
PRAZO_MAXIMO = timedelta(days=7)              # reserva só até 7 dias à frente


def idade(nascimento: date, hoje: date) -> int:
    """Calcula a idade completa em anos."""
    return hoje.year - nascimento.year - ((hoje.month, hoje.day) < (nascimento.month, nascimento.day))


def validar_retirada(retirada: datetime, agora: datetime):
    """Retorna None se o horário de retirada for válido, ou a mensagem de erro."""
    if retirada < agora + ANTECEDENCIA_MINIMA:
        return "A retirada deve ser marcada com pelo menos 30 minutos de antecedência."
    if retirada > agora + PRAZO_MAXIMO:
        return "A retirada pode ser marcada em até 7 dias."
    abre, fecha = HORARIO[retirada.weekday()]
    hora = retirada.hour + retirada.minute / 60
    if not (abre <= hora < fecha):
        return f"Fora do horário da loja neste dia ({abre}h às {fecha}h)."
    return None
