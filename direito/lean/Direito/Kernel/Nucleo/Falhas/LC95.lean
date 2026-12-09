import Direito.Kernel.Nucleo.Leis

/-! Gerado por `scripts/gerar_lean.py`; não edite. -/

set_option maxRecDepth 8192

namespace Direito.Kernel.Nucleo

/-- As remissões do texto vigente de `LC95` que falham (dispositivo → norma e endereço citados). -/
theorem rem_LC95 : falhasRemK C lei_LC95 = [] := by decide +kernel

/-- As falhas de numeração de `LC95`. -/
theorem num_LC95 : falhasNumK lei_LC95 = [
  ⟨.foraDeOrdem, 68, 0, "art [18, 1] antes de [18]"⟩ -- art.18 (fora-de-ordem)
  ] := by decide +kernel

end Direito.Kernel.Nucleo
