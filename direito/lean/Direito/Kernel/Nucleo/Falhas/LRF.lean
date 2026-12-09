import Direito.Kernel.Nucleo.Leis

/-! Gerado por `scripts/gerar_lean.py`; não edite. -/

set_option maxRecDepth 8192

namespace Direito.Kernel.Nucleo

/-- As remissões do texto vigente de `LRF` que falham (dispositivo → norma e endereço citados). -/
theorem rem_LRF : falhasRemK C lei_LRF = [
  ⟨.vetado, 538, 13, 277, 16, []⟩, -- art.8 → LRF art.4/inc.I/ali.c
  ⟨.inexistente, 344, 13, 358, 67, [358, 359, 357, 343, 0]⟩, -- art.48-A → LRF art.48/par.unico/inc.II
  ⟨.vetado, 405, 13, 281, 72, []⟩, -- art.53/inc.IV → LRF art.4/inc.II
  ⟨.vetado, 426, 13, 281, 72, []⟩, -- art.55/inc.I/ali.e → LRF art.4/inc.II
  ⟨.inexistente, 430, 13, 325, 73, [325, 326, 322, 0]⟩, -- art.55/inc.III/ali.b → LRF art.41/inc.II
  ⟨.vetado, 454, 13, 281, 72, []⟩, -- art.59/par.1/inc.I → LRF art.4/inc.II
  ⟨.inexistente, 530, 13, 357, 91, [357, 347, 343, 0]⟩, -- art.73-B → LRF art.48/par.unico
  ⟨.inexistente, 535, 13, 357, 91, [357, 347, 343, 0]⟩ -- art.73-C → LRF art.48/par.unico
  ] := by decide +kernel

/-- As falhas de numeração de `LRF`. -/
theorem num_LRF : falhasNumK lei_LRF = [] := by decide +kernel

end Direito.Kernel.Nucleo
