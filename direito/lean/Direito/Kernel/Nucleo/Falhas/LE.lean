import Direito.Kernel.Nucleo.Leis

/-! Gerado por `scripts/gerar_lean.py`; não edite. -/

set_option maxRecDepth 8192

namespace Direito.Kernel.Nucleo

/-- As remissões do texto vigente de `LE` que falham (dispositivo → norma e endereço citados). -/
theorem rem_LE : falhasRemK C lei_LE = [
  ⟨.revogado, 183, 12, 173, 17, []⟩, -- art.23/par.4/inc.II → LE art.23/par.1/inc.I
  ⟨.revogado, 223, 12, 715, 22, []⟩ -- art.24/par.1 → LE art.81
  ] := by decide +kernel

/-- As falhas de numeração de `LE`. -/
theorem num_LE : falhasNumK lei_LE = [] := by decide +kernel

end Direito.Kernel.Nucleo
