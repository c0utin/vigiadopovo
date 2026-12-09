import Direito.Kernel.Nucleo.Leis

/-! Gerado por `scripts/gerar_lean.py`; não edite. -/

set_option maxRecDepth 8192

namespace Direito.Kernel.Nucleo

/-- As remissões do texto vigente de `LRF` que falham (dispositivo → norma e endereço citados). -/
theorem rem_LRF : falhasRemK C lei_LRF = [
  ⟨.vetado, 535, 13, 276⟩, -- art.8 → LRF art.4/inc.I/ali.c
  ⟨.inexistente, 342, 13, 356⟩, -- art.48-A → LRF art.48/par.unico/inc.II
  ⟨.vetado, 402, 13, 280⟩, -- art.53/inc.IV → LRF art.4/inc.II
  ⟨.vetado, 423, 13, 280⟩, -- art.55/inc.I/ali.e → LRF art.4/inc.II
  ⟨.inexistente, 427, 13, 324⟩, -- art.55/inc.III/ali.b → LRF art.41/inc.II
  ⟨.vetado, 451, 13, 280⟩, -- art.59/par.1/inc.I → LRF art.4/inc.II
  ⟨.inexistente, 527, 13, 355⟩, -- art.73-B → LRF art.48/par.unico
  ⟨.inexistente, 532, 13, 355⟩ -- art.73-C → LRF art.48/par.unico
  ] := by decide +kernel

/-- As falhas de numeração de `LRF`. -/
theorem num_LRF : falhasNumK lei_LRF = [] := by decide +kernel

end Direito.Kernel.Nucleo
