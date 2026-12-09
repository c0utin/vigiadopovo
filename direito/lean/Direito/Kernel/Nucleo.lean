import Direito.Kernel.Ponte
import Direito.Kernel.Nucleo.Textos
import Direito.Resultados
import Direito.Kernel.Nucleo.Falhas.CF
import Direito.Kernel.Nucleo.Falhas.ADCT
import Direito.Kernel.Nucleo.Falhas.LC95
import Direito.Kernel.Nucleo.Falhas.CC
import Direito.Kernel.Nucleo.Falhas.CPC
import Direito.Kernel.Nucleo.Falhas.CP
import Direito.Kernel.Nucleo.Falhas.CPP
import Direito.Kernel.Nucleo.Falhas.CLT
import Direito.Kernel.Nucleo.Falhas.CTN
import Direito.Kernel.Nucleo.Falhas.CDC
import Direito.Kernel.Nucleo.Falhas.ECA
import Direito.Kernel.Nucleo.Falhas.L8112
import Direito.Kernel.Nucleo.Falhas.LE
import Direito.Kernel.Nucleo.Falhas.LRF
import Direito.Kernel.Nucleo.Falhas.CESP

/-! Gerado por `scripts/gerar_lean.py`; não edite. -/

namespace Direito.Kernel.Nucleo

theorem zip_CT : C.zip T = [(lei_CF, txt_CF), (lei_ADCT, txt_ADCT), (lei_LC95, txt_LC95), (lei_CC, txt_CC), (lei_CPC, txt_CPC), (lei_CP, txt_CP), (lei_CPP, txt_CPP), (lei_CLT, txt_CLT), (lei_CTN, txt_CTN), (lei_CDC, txt_CDC), (lei_ECA, txt_ECA), (lei_L8112, txt_L8112), (lei_LE, txt_LE), (lei_LRF, txt_LRF), (lei_CESP, txt_CESP)] := rfl

/-- Os números dos dados caem dentro das tabelas, e os identificadores são distintos. -/
theorem indices_CT : indices C T = true := by decide +kernel

/-- As pistas de cada remissão a endereço inexistente são as consultas de `causaEm`. -/
theorem pistas_CT : pistasOk C T = true := by decide +kernel

/-- As falhas do núcleo, inteiras (tipo, norma, dispositivo, detalhe, redação e causa), com o
texto de volta: exatamente `falhasConhecidas` (`Resultados.lean`). -/
theorem falhas_nucleo : (C.zip T).flatMap (fun p =>
    (falhasRemK C p.1).map (FalhaR.dec C T p.1 p.2) ++ (falhasNumK p.1).map (FalhaN.dec p.2)) =
    falhasConhecidas := by
  rw [zip_CT]
  simp only [List.flatMap_cons, List.flatMap_nil, List.append_nil, rem_CF, num_CF, rem_ADCT, num_ADCT, rem_LC95, num_LC95, rem_CC, num_CC, rem_CPC, num_CPC, rem_CP, num_CP, rem_CPP, num_CPP, rem_CLT, num_CLT, rem_CTN, num_CTN, rem_CDC, num_CDC, rem_ECA, num_ECA, rem_L8112, num_L8112, rem_LE, num_LE, rem_LRF, num_LRF, rem_CESP, num_CESP]
  decide +kernel

/-- As remissões que falham, com o texto de volta: (tipo, norma, dispositivo, norma citada, endereço citado). -/
def remissoesNucleo : List (Tipo × String × String × String × String) := [
  (.inexistente, "CF", "art.29/inc.XIV", "CF", "art.28/par.unico"), -- inexistente
  (.inexistente, "CF", "art.96/inc.I/ali.e", "CF", "art.169/par.unico"), -- inexistente
  (.inexistente, "ADCT", "art.22", "CF", "art.134/par.unico"), -- inexistente
  (.revogado, "ADCT", "art.71", "ADCT", "art.60/par.3"), -- revogado
  (.revogado, "ADCT", "art.107-A/par.6", "ADCT", "art.107"), -- revogado
  (.inexistente, "ADCT", "art.120/par.unico/inc.I/ali.b", "ADCT", "art.107/inc.I"), -- inexistente
  (.vetado, "CC", "art.1358-L/par.2", "CC", "art.1358-J/par.5"), -- vetado
  (.revogado, "CC", "art.1781", "CC", "art.1772"), -- revogado
  (.inexistente, "CPC", "art.1037/par.12/inc.II", "CPC", "art.1030/par.unico"), -- inexistente
  (.inexistente, "CP", "art.58/par.unico", "CP", "art.44/par.unico"), -- inexistente
  (.inexistente, "CPP", "art.38/par.1", "CPP", "art.24/par.unico"), -- inexistente
  (.revogado, "CPP", "art.77/inc.II", "CP", "art.51/par.1"), -- revogado
  (.inexistente, "CPP", "art.131/inc.II", "CP", "art.74/inc.II/ali.b"), -- inexistente
  (.revogado, "CPP", "art.211/par.unico", "CPP", "art.538/par.2"), -- revogado
  (.revogado, "CPP", "art.211/par.unico", "CPP", "art.561"), -- revogado
  (.inexistente, "CPP", "art.282/par.4", "CPP", "art.312/par.unico"), -- inexistente
  (.inexistente, "CPP", "art.387/inc.VI", "CP", "art.73/par.1"), -- inexistente
  (.revogado, "CPP", "art.571/inc.II", "CPP", "art.500"), -- revogado
  (.revogado, "CPP", "art.571/inc.III", "CPP", "art.537"), -- revogado
  (.revogado, "CPP", "art.571/inc.VI", "CPP", "art.500"), -- revogado
  (.revogado, "CPP", "art.597", "CPP", "art.393"), -- revogado
  (.inexistente, "CPP", "art.625/par.3", "CPP", "art.624/par.unico"), -- inexistente
  (.inexistente, "CPP", "art.650/inc.I", "CF", "art.101/inc.I/ali.g"), -- inexistente
  (.inexistente, "CPP", "art.660/par.6", "CPP", "art.289/par.unico"), -- inexistente
  (.inexistente, "CPP", "art.665/par.unico", "CPP", "art.289/par.unico"), -- inexistente
  (.inexistente, "CPP", "art.688/par.1", "CP", "art.37/par.3"), -- inexistente
  (.inexistente, "CPP", "art.696/inc.I", "CP", "art.46/par.unico"), -- inexistente
  (.inexistente, "CPP", "art.760", "CP", "art.78/par.3"), -- inexistente
  (.inexistente, "CPP", "art.761", "CP", "art.84/par.2"), -- inexistente
  (.inexistente, "CPP", "art.764", "CP", "art.88/par.1/inc.III"), -- inexistente
  (.inexistente, "CLT", "art.410", "CLT", "art.405/ali.a"), -- inexistente
  (.revogado, "CLT", "art.413/par.unico", "CLT", "art.375"), -- revogado
  (.inexistente, "CLT", "art.413/par.unico", "CLT", "art.376/par.unico"), -- inexistente
  (.revogado, "CLT", "art.413/par.unico", "CLT", "art.378"), -- revogado
  (.revogado, "CLT", "art.413/par.unico", "CLT", "art.384"), -- revogado
  (.revogado, "CLT", "art.416", "CLT", "art.422"), -- revogado
  (.revogado, "CLT", "art.555/ali.b", "CLT", "art.536"), -- revogado
  (.revogado, "CLT", "art.688", "CLT", "art.686"), -- revogado
  (.revogado, "CLT", "art.702/par.1", "CLT", "art.902"), -- revogado
  (.revogado, "CTN", "art.74/inc.III", "CTN", "art.52"), -- revogado
  (.inexistente, "CTN", "art.90", "CTN", "art.88/inc.II"), -- inexistente
  (.revogado, "CTN", "art.91", "CTN", "art.86"), -- revogado
  (.inexistente, "CTN", "art.97/inc.III", "CTN", "art.52/par.3/inc.I"), -- inexistente
  (.revogado, "CTN", "art.213", "CTN", "art.52"), -- revogado
  (.revogado, "CTN", "art.213/par.unico", "CTN", "art.60"), -- revogado
  (.revogado, "CTN", "art.215", "CTN", "art.52"), -- revogado
  (.vetado, "CDC", "art.43", "CDC", "art.86"), -- vetado
  (.vetado, "CDC", "art.103/par.3", "CDC", "art.16"), -- vetado
  (.vetado, "ECA", "art.89/par.unico", "ECA", "art.89-A/par.unico"), -- vetado
  (.inexistente, "ECA", "art.90/par.2", "ECA", "art.4/par.unico"), -- inexistente
  (.inexistente, "ECA", "art.190-A/par.1", "ECA", "art.190-A/par.1/inc.II"), -- inexistente
  (.inexistente, "ECA", "art.190-A/par.2", "ECA", "art.190-A/par.1/inc.I"), -- inexistente
  (.inexistente, "ECA", "art.261", "ECA", "art.90/par.unico"), -- inexistente
  (.revogado, "L8112", "art.78", "L8112", "art.78/par.1"), -- revogado
  (.inexistente, "L8112", "art.249", "L8112", "art.231/par.1"), -- inexistente
  (.revogado, "LE", "art.23/par.4/inc.II", "LE", "art.23/par.1/inc.I"), -- revogado
  (.revogado, "LE", "art.24/par.1", "LE", "art.81"), -- revogado
  (.vetado, "LRF", "art.8", "LRF", "art.4/inc.I/ali.c"), -- vetado
  (.inexistente, "LRF", "art.48-A", "LRF", "art.48/par.unico/inc.II"), -- inexistente
  (.vetado, "LRF", "art.53/inc.IV", "LRF", "art.4/inc.II"), -- vetado
  (.vetado, "LRF", "art.55/inc.I/ali.e", "LRF", "art.4/inc.II"), -- vetado
  (.inexistente, "LRF", "art.55/inc.III/ali.b", "LRF", "art.41/inc.II"), -- inexistente
  (.vetado, "LRF", "art.59/par.1/inc.I", "LRF", "art.4/inc.II"), -- vetado
  (.inexistente, "LRF", "art.73-B", "LRF", "art.48/par.unico"), -- inexistente
  (.inexistente, "LRF", "art.73-C", "LRF", "art.48/par.unico"), -- inexistente
  (.inconstitucional, "CESP", "art.58", "CESP", "art.62"), -- inconstitucional
  (.inexistente, "CESP", "art.69/inc.II/ali.d", "CF", "art.169/par.unico") -- inexistente
  ]

theorem remissoes_nucleo : (C.zip T).flatMap (fun p => (falhasRemK C p.1).map (decR T p.2)) = remissoesNucleo := by
  rw [zip_CT]
  simp only [List.flatMap_cons, List.flatMap_nil, List.append_nil, rem_CF, rem_ADCT, rem_LC95, rem_CC, rem_CPC, rem_CP, rem_CPP, rem_CLT, rem_CTN, rem_CDC, rem_ECA, rem_L8112, rem_LE, rem_LRF, rem_CESP]
  decide +kernel

end Direito.Kernel.Nucleo
