import Direito.Kernel.Nucleo.Leis

/-! Gerado por `scripts/gerar_lean.py`; não edite. -/

set_option maxRecDepth 8192

namespace Direito.Kernel.Nucleo

/-- As remissões do texto vigente de `CTN` que falham (dispositivo → norma e endereço citados). -/
theorem rem_CTN : falhasRemK C lei_CTN = [
  ⟨.revogado, 716, 8, 670⟩, -- art.74/inc.III → CTN art.52
  ⟨.inexistente, 781, 8, 768⟩, -- art.90 → CTN art.88/inc.II
  ⟨.revogado, 783, 8, 765⟩, -- art.91 → CTN art.86
  ⟨.inexistente, 809, 8, 671⟩, -- art.97/inc.III → CTN art.52/par.3/inc.I
  ⟨.revogado, 567, 8, 670⟩, -- art.213 → CTN art.52
  ⟨.revogado, 568, 8, 681⟩, -- art.213/par.unico → CTN art.60
  ⟨.revogado, 570, 8, 670⟩ -- art.215 → CTN art.52
  ] := by decide +kernel

/-- As falhas de numeração de `CTN`. -/
theorem num_CTN : falhasNumK lei_CTN = [] := by decide +kernel

end Direito.Kernel.Nucleo
