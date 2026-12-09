import Direito.Basico

/-! O corpus: cada norma lida do seu arquivo em `dados/`, gerado do texto oficial
por `scripts/estruturar.py`, que também gera este arquivo. -/

namespace Direito

/-- Constituição Federal de 1988. Dados: SHA-256 `eab421dcc1f84ea4b67862c1c2d24ac31b391a1e308dc2ac2d472f174eba5d9a`. -/
def CF : Norma := Norma.ler "CF" (include_str "../dados/CF.tsv")

/-- Ato das Disposições Constitucionais Transitórias. Dados: SHA-256 `21f0afe57b5a035a4f30569288bd5195a74615811be3e72bfa0c000852acb543`. -/
def ADCT : Norma := Norma.ler "ADCT" (include_str "../dados/ADCT.tsv")

/-- Lei Complementar nº 95/1998 (elaboração das leis). Dados: SHA-256 `a4c55e5956ae3d74bf081b1844cb10fa952835d9b3d39c061b71a77ef0cde6de`. -/
def LC95 : Norma := Norma.ler "LC95" (include_str "../dados/LC95.tsv")

/-- Código Civil (Lei nº 10.406/2002). Dados: SHA-256 `da3d2ed149982cd8750b7cbff4d4c484677d930dc98f8fb8d4a8f86cee09c913`. -/
def CC : Norma := Norma.ler "CC" (include_str "../dados/CC.tsv")

/-- Código de Processo Civil (Lei nº 13.105/2015). Dados: SHA-256 `7cf4b943d8bd77d06641379e9be1e9cd7e9bf26785572945a1d24eb5fc7e4277`. -/
def CPC : Norma := Norma.ler "CPC" (include_str "../dados/CPC.tsv")

/-- Código Penal (Decreto-Lei nº 2.848/1940). Dados: SHA-256 `23f78911333478f9547111fb52320eab349754e9eee2d5862bbca33018e5f3a6`. -/
def CP : Norma := Norma.ler "CP" (include_str "../dados/CP.tsv")

/-- Código de Processo Penal (Decreto-Lei nº 3.689/1941). Dados: SHA-256 `ac6e3b58c47923cff086645ca51952730c6ac43bc38ab816786a912cae5b9b3f`. -/
def CPP : Norma := Norma.ler "CPP" (include_str "../dados/CPP.tsv")

/-- Consolidação das Leis do Trabalho (Decreto-Lei nº 5.452/1943). Dados: SHA-256 `705ba97649a60ebfad884df542a4a2c042786502c6a3280d1c7a0bd895ebef00`. -/
def CLT : Norma := Norma.ler "CLT" (include_str "../dados/CLT.tsv")

/-- Código Tributário Nacional (Lei nº 5.172/1966). Dados: SHA-256 `4154e7de48544d395b371f3f1390450f8a548504201cf0d93f7779c52f491ecf`. -/
def CTN : Norma := Norma.ler "CTN" (include_str "../dados/CTN.tsv")

/-- Código de Defesa do Consumidor (Lei nº 8.078/1990). Dados: SHA-256 `f6a7c0e0227467d65b50a2f08ce5ad41c76523dd49be2c2e0ea9b6fbc1ab682b`. -/
def CDC : Norma := Norma.ler "CDC" (include_str "../dados/CDC.tsv")

/-- Estatuto da Criança e do Adolescente (Lei nº 8.069/1990). Dados: SHA-256 `ecc2b1b274afd2229c09d6916255e38276dc8510519012f9e9fb40d18a407ef2`. -/
def ECA : Norma := Norma.ler "ECA" (include_str "../dados/ECA.tsv")

/-- Regime dos servidores públicos federais (Lei nº 8.112/1990). Dados: SHA-256 `f2c1626d6e551389c5d4a0ea380e156f2794204ae94dfcd5e5d5995923dbdba8`. -/
def L8112 : Norma := Norma.ler "L8112" (include_str "../dados/L8112.tsv")

/-- Lei das Eleições (Lei nº 9.504/1997). Dados: SHA-256 `72eb9cc6cff6d51a4f2b7312d4f5aaa75cfa3bbf399315074ffabfc003760f47`. -/
def LE : Norma := Norma.ler "LE" (include_str "../dados/LE.tsv")

/-- Lei de Responsabilidade Fiscal (LC nº 101/2000). Dados: SHA-256 `f7397e74bbb277210a78910a74df33ad546852d8eae906f7552e1c3c6b337e32`. -/
def LRF : Norma := Norma.ler "LRF" (include_str "../dados/LRF.tsv")

/-- Constituição do Estado de São Paulo. Dados: SHA-256 `dc88a0153727bdea98a847a3e7ff6d5bfdcafc6cf7c109f52e5dc25a18565f68`. -/
def CESP : Norma := Norma.ler "CESP" (include_str "../dados/CESP.tsv")

def corpus : List Norma :=
  [CF, ADCT, LC95, CC, CPC, CP, CPP, CLT, CTN, CDC, ECA, L8112, LE, LRF, CESP]

end Direito
