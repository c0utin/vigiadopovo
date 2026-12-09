import Direito.Kernel.Nucleo.Leis

/-! Gerado por `scripts/gerar_lean.py`; não edite. -/

set_option maxRecDepth 8192

namespace Direito.Kernel.Nucleo

/-- As remissões do texto vigente de `CESP` que falham (dispositivo → norma e endereço citados). -/
theorem rem_CESP : falhasRemK C lei_CESP = [
  ⟨.inconstitucional, 1069, 14, 1077, 20, []⟩, -- art.58 → CESP art.62
  ⟨.inexistente, 1098, 0, 1130, 22, [1130, 1119, 1118, 0]⟩ -- art.69/inc.II/ali.d → CF art.169/par.unico
  ] := by decide +kernel

/-- As falhas de numeração de `CESP`. -/
theorem num_CESP : falhasNumK lei_CESP = [
  ⟨.unicoComOutros, 1084, 23, "parágrafo único e parágrafos numerados"⟩ -- art.63/par.unico (unico-com-outros)
  ] := by decide +kernel

end Direito.Kernel.Nucleo
