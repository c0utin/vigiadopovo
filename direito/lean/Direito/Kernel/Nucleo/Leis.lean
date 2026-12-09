import Direito.Kernel.Nucleo.Dados.CF
import Direito.Kernel.Nucleo.Dados.ADCT
import Direito.Kernel.Nucleo.Dados.LC95
import Direito.Kernel.Nucleo.Dados.CC
import Direito.Kernel.Nucleo.Dados.CPC
import Direito.Kernel.Nucleo.Dados.CP
import Direito.Kernel.Nucleo.Dados.CPP
import Direito.Kernel.Nucleo.Dados.CLT
import Direito.Kernel.Nucleo.Dados.CTN
import Direito.Kernel.Nucleo.Dados.CDC
import Direito.Kernel.Nucleo.Dados.ECA
import Direito.Kernel.Nucleo.Dados.L8112
import Direito.Kernel.Nucleo.Dados.LE
import Direito.Kernel.Nucleo.Dados.LRF
import Direito.Kernel.Nucleo.Dados.CESP

/-! Gerado por `scripts/gerar_lean.py`; não edite. -/

namespace Direito.Kernel.Nucleo

/-- O núcleo em números, na ordem de `Direito.corpus`. -/
def C : List Lei := [lei_CF, lei_ADCT, lei_LC95, lei_CC, lei_CPC, lei_CP, lei_CPP, lei_CLT, lei_CTN, lei_CDC, lei_ECA, lei_L8112, lei_LE, lei_LRF, lei_CESP]

theorem mascaras : Mascaras C := by
  intro L hL
  simp only [C, List.mem_cons, List.not_mem_nil, or_false] at hL
  rcases hL with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact mascara_CF
  · exact mascara_ADCT
  · exact mascara_LC95
  · exact mascara_CC
  · exact mascara_CPC
  · exact mascara_CP
  · exact mascara_CPP
  · exact mascara_CLT
  · exact mascara_CTN
  · exact mascara_CDC
  · exact mascara_ECA
  · exact mascara_L8112
  · exact mascara_LE
  · exact mascara_LRF
  · exact mascara_CESP

end Direito.Kernel.Nucleo
