import Direito.Kernel.Nucleo.Leis

/-! Gerado por `scripts/gerar_lean.py`; não edite. -/

set_option maxRecDepth 8192

namespace Direito.Kernel.Nucleo

/-- As remissões do texto vigente de `L8112` que falham (dispositivo → norma e endereço citados). -/
theorem rem_L8112 : falhasRemK C lei_L8112 = [
  ⟨.revogado, 761, 11, 762, 2, []⟩, -- art.78 → L8112 art.78/par.1
  ⟨.inexistente, 549, 11, 511, 65, [511, 511, 510, 0]⟩ -- art.249 → L8112 art.231/par.1
  ] := by decide +kernel

/-- As falhas de numeração de `L8112`. -/
theorem num_L8112 : falhasNumK lei_L8112 = [] := by decide +kernel

end Direito.Kernel.Nucleo
