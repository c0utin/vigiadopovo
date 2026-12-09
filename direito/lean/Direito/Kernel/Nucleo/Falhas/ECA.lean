import Direito.Kernel.Nucleo.Leis

/-! Gerado por `scripts/gerar_lean.py`; não edite. -/

set_option maxRecDepth 8192

namespace Direito.Kernel.Nucleo

/-- As remissões do texto vigente de `ECA` que falham (dispositivo → norma e endereço citados). -/
theorem rem_ECA : falhasRemK C lei_ECA = [
  ⟨.vetado, 1168, 10, 1167, 25, []⟩, -- art.89/par.unico → ECA art.89-A/par.unico
  ⟨.inexistente, 1182, 10, 905, 27, [905, 895, 894, 0]⟩, -- art.90/par.2 → ECA art.4/par.unico
  ⟨.inexistente, 475, 10, 477, 55, [477, 478, 475, 471, 0]⟩, -- art.190-A/par.1 → ECA art.190-A/par.1/inc.II
  ⟨.inexistente, 479, 10, 476, 56, [476, 478, 475, 471, 0]⟩, -- art.190-A/par.2 → ECA art.190-A/par.1/inc.I
  ⟨.inexistente, 846, 10, 1187, 78, [1187, 1181, 1172, 0]⟩ -- art.261 → ECA art.90/par.unico
  ] := by decide +kernel

/-- As falhas de numeração de `ECA`. -/
theorem num_ECA : falhasNumK lei_ECA = [
  ⟨.repeticao, 803, 0, "inc [2] duas vezes"⟩ -- art.260-E/inc.II (repeticao)
  ] := by decide +kernel

end Direito.Kernel.Nucleo
