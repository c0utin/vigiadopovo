import Direito.Kernel.Nucleo.Leis

/-! Gerado por `scripts/gerar_lean.py`; não edite. -/

set_option maxRecDepth 8192

namespace Direito.Kernel.Nucleo

/-- As remissões do texto vigente de `CC` que falham (dispositivo → norma e endereço citados). -/
theorem rem_CC : falhasRemK C lei_CC = [
  ⟨.vetado, 879, 3, 875, 89, []⟩, -- art.1358-L/par.2 → CC art.1358-J/par.5
  ⟨.revogado, 1967, 3, 1949, 138, []⟩ -- art.1781 → CC art.1772
  ] := by decide +kernel

/-- As falhas de numeração de `CC`. -/
theorem num_CC : falhasNumK lei_CC = [] := by decide +kernel

end Direito.Kernel.Nucleo
