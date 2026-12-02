import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prospeccao"))
import djen  # noqa: E402
import envio  # noqa: E402
from datetime import datetime  # noqa: E402


def lead(cnpj, razao, socios=None):
    return {"cnpj": cnpj, "trilha": "pericia", "razao": razao, "empresa": razao, "socios": socios or []}


def grupo(*nomes):
    return {"areas": ["consumidor"], "termos": ["danos elétricos"], "processos": 1, "ultima": "2026-11-20",
            "nomes": [djen.norm(n) for n in nomes]}


class TestDjen(unittest.TestCase):
    def test_tokens_ignoram_genericos_e_nome_cortado(self):
        self.assertEqual(djen.tokens_do_escritorio("Alex Ribeiro e Advogados Associad"), ["alex", "ribeiro"])
        self.assertEqual(djen.tokens_do_escritorio("Juliano Studzinski - Sociedade Individual de Advocacia"),
                         ["juliano", "studzinski"])

    def test_sociedade_individual_casa_pelo_nome_do_advogado(self):
        r = djen.casar([lead("1", "Juliano Studzinski - Sociedade Individual de Advocacia")],
                       [grupo("JULIANO STUDZINSKI", "FULANO DA COPEL")])
        self.assertEqual(r["1"]["via"], "nome")

    def test_nome_comum_nao_casa(self):
        r = djen.casar([lead("1", "Paula Souza Sociedade Individual de Advocacia"),
                        lead("2", "Oliveira Lima Advogados")],
                       [grupo("LUCAS PECINHA DE PAULA E SOUZA", "LUIZ ALBERTO DE OLIVEIRA LIMA")])
        self.assertEqual(r, {})

    def test_sobrenomes_de_socios_juntos_na_publicacao(self):
        r = djen.casar([lead("1", "Salata & Wippel Advogados")], [grupo("JACKSON LUIZ SALATA", "TOMMY FARAGO WIPPEL")])
        self.assertEqual(r["1"]["via"], "sobrenomes")
        r = djen.casar([lead("1", "Celina Pereira Sociedade Individual de Advocacia")],
                       [grupo("TERESA CELINA ALVIM", "DAVID PEREIRA CARDOSO")])
        self.assertEqual(r, {})  # nome de pessoa não se monta com dois advogados diferentes

    def test_socio_do_cnpj(self):
        r = djen.casar([lead("1", "Omma Advogados", socios=["Maria Fernanda Omairi"])], [grupo("MARIA FERNANDA OMAIRI")])
        self.assertEqual(r["1"]["via"], "sócio")

    def test_sobrenome_unico_raro(self):
        r = djen.casar([lead("1", "Leitner - Sociedade Individual de Advocacia"), lead("2", "Pinheiro Advocacia")],
                       [grupo("ROBERTO OLIVIER LEITNER", "VLADIMIR PINHEIRO")])
        self.assertEqual(set(r), {"1"})

    def test_fila_so_manda_pericia_para_alvos(self):
        leads = [dict(lead("1", "A Advogados"), celular="41999990001", mensagem="Olá {saudacao}", empresa="Fulano Adv"),
                 dict(lead("2", "B Advogados"), celular="41999990002", mensagem="Olá {saudacao}", empresa="Beltrano Adv")]
        agora = datetime(2026, 12, 2, 9, 0, tzinfo=envio.BRT)
        f = envio.montar_fila(leads, {"meta": 10, "pericia": 10}, {}, agora, alvos={"2": {}})
        self.assertEqual([i["cnpj"] for i in f], ["2"])
        f = envio.montar_fila(leads, {"meta": 10, "pericia": 10}, {}, agora)
        self.assertEqual(len(f), 2)


if __name__ == "__main__":
    unittest.main()
