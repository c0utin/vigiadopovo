import Direito.Kernel.Nucleo.Leis

/-! Gerado por `scripts/gerar_lean.py`; não edite. -/

set_option maxRecDepth 8192

namespace Direito.Kernel.Nucleo

/-- As remissões do texto vigente de `CP` que falham (dispositivo → norma e endereço citados). -/
theorem rem_CP : falhasRemK C lei_CP = [
  ⟨.inexistente, 1190, 5, 1148, 10, [1148, 1143, 1139, 0]⟩ -- art.58/par.unico → CP art.44/par.unico
  ] := by decide +kernel

/-- As falhas de numeração de `CP`. -/
theorem num_CP : falhasNumK lei_CP = [
  ⟨.unicoComOutros, 593, 0, "parágrafo único e parágrafos numerados"⟩, -- art.216-A/par.unico (unico-com-outros)
  ⟨.foraDeOrdem, 775, 69, "par [1, 1] antes de [1]"⟩, -- art.272/par.1 (fora-de-ordem)
  ⟨.lacuna, 551, 0, "art [196] → [198]"⟩, -- art.198 (lacuna)
  ⟨.lacuna, 1116, 33, "art [359, 18] → [359, 20]"⟩ -- art.359-T (lacuna)
  ] := by decide +kernel

end Direito.Kernel.Nucleo
