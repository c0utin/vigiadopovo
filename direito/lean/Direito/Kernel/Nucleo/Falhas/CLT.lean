import Direito.Kernel.Nucleo.Leis

/-! Gerado por `scripts/gerar_lean.py`; não edite. -/

set_option maxRecDepth 8192

namespace Direito.Kernel.Nucleo

/-- As remissões do texto vigente de `CLT` que falham (dispositivo → norma e endereço citados). -/
theorem rem_CLT : falhasRemK C lei_CLT = [
  ⟨.inexistente, 896, 7, 875, 63, [875, 878, 874, 0]⟩, -- art.410 → CLT art.405/ali.a
  ⟨.revogado, 902, 7, 766, 64, []⟩, -- art.413/par.unico → CLT art.375
  ⟨.inexistente, 902, 7, 769, 65, [769, 768, 767, 0]⟩, -- art.413/par.unico → CLT art.376/par.unico
  ⟨.revogado, 902, 7, 771, 66, []⟩, -- art.413/par.unico → CLT art.378
  ⟨.revogado, 902, 7, 781, 67, []⟩, -- art.413/par.unico → CLT art.384
  ⟨.revogado, 906, 7, 913, 68, []⟩, -- art.416 → CLT art.422
  ⟨.revogado, 1502, 7, 1408, 100, []⟩, -- art.555/ali.b → CLT art.536
  ⟨.revogado, 2122, 7, 2120, 135, []⟩, -- art.688 → CLT art.686
  ⟨.revogado, 2175, 7, 2943, 138, []⟩ -- art.702/par.1 → CLT art.902
  ] := by decide +kernel

/-- As falhas de numeração de `CLT`. -/
theorem num_CLT : falhasNumK lei_CLT = [
  ⟨.unicoComOutros, 963, 22, "parágrafo único e parágrafos numerados"⟩, -- art.433/par.unico (unico-com-outros)
  ⟨.unicoComOutros, 1366, 103, "parágrafo único e parágrafos numerados"⟩, -- art.526/par.unico (unico-com-outros)
  ⟨.unicoComOutros, 1536, 10, "parágrafo único e parágrafos numerados"⟩, -- art.573/par.unico (unico-com-outros)
  ⟨.lacuna, 2110, 124, "par começa em [2]"⟩, -- art.682/par.2 (lacuna)
  ⟨.unicoComOutros, 2843, 158, "parágrafo único e parágrafos numerados"⟩, -- art.894/par.unico (unico-com-outros)
  ⟨.unicoComOutros, 2947, 10, "parágrafo único e parágrafos numerados"⟩ -- art.904/par.unico (unico-com-outros)
  ] := by decide +kernel

end Direito.Kernel.Nucleo
