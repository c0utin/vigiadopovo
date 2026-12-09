import Direito.Kernel.Nucleo.Leis

/-! Gerado por `scripts/gerar_lean.py`; não edite. -/

set_option maxRecDepth 8192

namespace Direito.Kernel.Nucleo

/-- As remissões do texto vigente de `ADCT` que falham (dispositivo → norma e endereço citados). -/
theorem rem_ADCT : falhasRemK C lei_ADCT = [
  ⟨.inexistente, 304, 0, 413⟩, -- art.22 → CF art.134/par.unico
  ⟨.revogado, 537, 1, 513⟩, -- art.71 → ADCT art.60/par.3
  ⟨.revogado, 55, 1, 45⟩, -- art.107-A/par.6 → ADCT art.107
  ⟨.inexistente, 134, 1, 63⟩ -- art.120/par.unico/inc.I/ali.b → ADCT art.107/inc.I
  ] := by decide +kernel

/-- As falhas de numeração de `ADCT`. -/
theorem num_ADCT : falhasNumK lei_ADCT = [] := by decide +kernel

end Direito.Kernel.Nucleo
