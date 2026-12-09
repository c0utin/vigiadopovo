import Direito.Kernel.Nucleo.Leis

/-! Gerado por `scripts/gerar_lean.py`; não edite. -/

set_option maxRecDepth 8192

namespace Direito.Kernel.Nucleo

/-- As remissões do texto vigente de `CPC` que falham (dispositivo → norma e endereço citados). -/
theorem rem_CPC : falhasRemK C lei_CPC = [
  ⟨.inexistente, 227, 4, 182, 184, [182, 180, 169, 0]⟩ -- art.1037/par.12/inc.II → CPC art.1030/par.unico
  ] := by decide +kernel

/-- As falhas de numeração de `CPC`. -/
theorem num_CPC : falhasNumK lei_CPC = [] := by decide +kernel

end Direito.Kernel.Nucleo
