import json
import os

ARQUIVO_RANKING = "ranking_online.json"
TAMANHO_RANKING = 5


class Ranking:
    """Guarda as melhores pontuações de equipe do modo online."""

    def __init__(self, nome_arquivo=ARQUIVO_RANKING, tamanho=TAMANHO_RANKING):
        pasta = os.path.dirname(os.path.abspath(__file__))
        self.caminho = os.path.join(pasta, nome_arquivo)
        self.tamanho = tamanho
        self.entradas = self._carregar()

    def _carregar(self):
        try:
            with open(self.caminho, "r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)
            entradas = [
                {"nome": str(e["nome"])[:20], "pontos": int(e["pontos"])}
                for e in dados
            ]
        except (OSError, ValueError, TypeError, KeyError):
            return []
        entradas.sort(key=lambda e: e["pontos"], reverse=True)
        return entradas[:self.tamanho]

    def _salvar(self):
        try:
            with open(self.caminho, "w", encoding="utf-8") as arquivo:
                json.dump(self.entradas, arquivo, ensure_ascii=False, indent=2)
        except OSError:
            pass

    def registrar(self, resultados):
        """Recebe [(nome, pontos), ...] e devolve o ranking atualizado.

        Cada item devolvido tem 'atual' = True se veio desta partida.
        """
        todas = [(e, False) for e in self.entradas]
        for nome, pontos in resultados:
            if isinstance(pontos, int) and pontos > 0:
                todas.append(({"nome": str(nome)[:20], "pontos": pontos}, True))

        # sort é estável: em empate, quem já estava no ranking fica na frente
        todas.sort(key=lambda par: par[0]["pontos"], reverse=True)
        todas = todas[:self.tamanho]

        self.entradas = [entrada for entrada, _ in todas]
        self._salvar()
        return [
            {"nome": e["nome"], "pontos": e["pontos"], "atual": atual}
            for e, atual in todas
        ]
