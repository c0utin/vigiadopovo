import Direito.Kernel.Nucleo.Leis

/-! Gerado por `scripts/gerar_lean.py`; não edite. -/

set_option maxRecDepth 8192

namespace Direito.Kernel.Nucleo

/-- As remissões do texto vigente de `CP` que falham (dispositivo → norma e endereço citados). -/
theorem rem_CP : falhasRemK C lei_CP = [
  ⟨.inexistente, 1188, 5, 1146⟩ -- art.58/par.unico → CP art.44/par.unico
  ] := by decide +kernel

/-- As falhas de numeração de `CP`. -/
theorem num_CP : falhasNumK lei_CP = [
  (.unicoComOutros, 592), -- art.216-A/par.unico (unico-com-outros)
  (.foraDeOrdem, 774), -- art.272/par.1 (fora-de-ordem)
  (.lacuna, 550), -- art.198 (lacuna)
  (.lacuna, 1115) -- art.359-T (lacuna)
  ] := by decide +kernel

end Direito.Kernel.Nucleo
