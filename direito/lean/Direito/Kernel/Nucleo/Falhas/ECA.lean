import Direito.Kernel.Nucleo.Leis

/-! Gerado por `scripts/gerar_lean.py`; não edite. -/

set_option maxRecDepth 8192

namespace Direito.Kernel.Nucleo

/-- As remissões do texto vigente de `ECA` que falham (dispositivo → norma e endereço citados). -/
theorem rem_ECA : falhasRemK C lei_ECA = [
  ⟨.vetado, 1166, 10, 1165⟩, -- art.89/par.unico → ECA art.89-A/par.unico
  ⟨.inexistente, 1180, 10, 903⟩, -- art.90/par.2 → ECA art.4/par.unico
  ⟨.inexistente, 474, 10, 476⟩, -- art.190-A/par.1 → ECA art.190-A/par.1/inc.II
  ⟨.inexistente, 477, 10, 475⟩, -- art.190-A/par.2 → ECA art.190-A/par.1/inc.I
  ⟨.inexistente, 844, 10, 1185⟩ -- art.261 → ECA art.90/par.unico
  ] := by decide +kernel

/-- As falhas de numeração de `ECA`. -/
theorem num_ECA : falhasNumK lei_ECA = [
  (.repeticao, 801) -- art.260-E/inc.II (repeticao)
  ] := by decide +kernel

end Direito.Kernel.Nucleo
