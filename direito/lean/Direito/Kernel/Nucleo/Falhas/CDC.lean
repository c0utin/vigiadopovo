import Direito.Kernel.Nucleo.Leis

/-! Gerado por `scripts/gerar_lean.py`; não edite. -/

set_option maxRecDepth 8192

namespace Direito.Kernel.Nucleo

/-- As remissões do texto vigente de `CDC` que falham (dispositivo → norma e endereço citados). -/
theorem rem_CDC : falhasRemK C lei_CDC = [
  ⟨.vetado, 219, 9, 449, 4, []⟩, -- art.43 → CDC art.86
  ⟨.vetado, 19, 9, 100, 28, []⟩ -- art.103/par.3 → CDC art.16
  ] := by decide +kernel

/-- As falhas de numeração de `CDC`. -/
theorem num_CDC : falhasNumK lei_CDC = [] := by decide +kernel

end Direito.Kernel.Nucleo
