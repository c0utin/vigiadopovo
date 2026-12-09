import Direito.Kernel.Nucleo.Leis

/-! Gerado por `scripts/gerar_lean.py`; não edite. -/

set_option maxRecDepth 8192

namespace Direito.Kernel.Nucleo

/-- As remissões do texto vigente de `CF` que falham (dispositivo → norma e endereço citados). -/
theorem rem_CF : falhasRemK C lei_CF = [
  ⟨.inexistente, 1913, 0, 1855⟩, -- art.29/inc.XIV → CF art.28/par.unico
  ⟨.inexistente, 2703, 0, 1127⟩ -- art.96/inc.I/ali.e → CF art.169/par.unico
  ] := by decide +kernel

/-- As falhas de numeração de `CF`. -/
theorem num_CF : falhasNumK lei_CF = [
  (.lacuna, 244), -- art.114/inc.IX (lacuna)
  (.foraDeOrdem, 2223) -- art.5/inc.XLVI-A (fora-de-ordem)
  ] := by decide +kernel

end Direito.Kernel.Nucleo
