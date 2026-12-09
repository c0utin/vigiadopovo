import Direito.Kernel.Nucleo.Leis

/-! Gerado por `scripts/gerar_lean.py`; não edite. -/

set_option maxRecDepth 8192

namespace Direito.Kernel.Nucleo

/-- As remissões do texto vigente de `CLT` que falham (dispositivo → norma e endereço citados). -/
theorem rem_CLT : falhasRemK C lei_CLT = [
  ⟨.inexistente, 894, 7, 873⟩, -- art.410 → CLT art.405/ali.a
  ⟨.revogado, 900, 7, 765⟩, -- art.413/par.unico → CLT art.375
  ⟨.inexistente, 900, 7, 767⟩, -- art.413/par.unico → CLT art.376/par.unico
  ⟨.revogado, 900, 7, 769⟩, -- art.413/par.unico → CLT art.378
  ⟨.revogado, 900, 7, 779⟩, -- art.413/par.unico → CLT art.384
  ⟨.revogado, 904, 7, 911⟩, -- art.416 → CLT art.422
  ⟨.revogado, 1500, 7, 1406⟩, -- art.555/ali.b → CLT art.536
  ⟨.revogado, 2120, 7, 2118⟩, -- art.688 → CLT art.686
  ⟨.revogado, 2173, 7, 2941⟩ -- art.702/par.1 → CLT art.902
  ] := by decide +kernel

/-- As falhas de numeração de `CLT`. -/
theorem num_CLT : falhasNumK lei_CLT = [
  (.unicoComOutros, 961), -- art.433/par.unico (unico-com-outros)
  (.unicoComOutros, 1364), -- art.526/par.unico (unico-com-outros)
  (.unicoComOutros, 1534), -- art.573/par.unico (unico-com-outros)
  (.lacuna, 2108), -- art.682/par.2 (lacuna)
  (.unicoComOutros, 2841), -- art.894/par.unico (unico-com-outros)
  (.unicoComOutros, 2945) -- art.904/par.unico (unico-com-outros)
  ] := by decide +kernel

end Direito.Kernel.Nucleo
