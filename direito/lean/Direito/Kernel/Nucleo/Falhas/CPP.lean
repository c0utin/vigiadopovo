import Direito.Kernel.Nucleo.Leis

/-! Gerado por `scripts/gerar_lean.py`; não edite. -/

set_option maxRecDepth 8192

namespace Direito.Kernel.Nucleo

/-- As remissões do texto vigente de `CPP` que falham (dispositivo → norma e endereço citados). -/
theorem rem_CPP : falhasRemK C lei_CPP = [
  ⟨.inexistente, 901, 6, 388⟩, -- art.38/par.1 → CPP art.24/par.unico
  ⟨.revogado, 1982, 5, 1179⟩, -- art.77/inc.II → CP art.51/par.1
  ⟨.inexistente, 96, 5, 1266⟩, -- art.131/inc.II → CP art.74/inc.II/ali.b
  ⟨.revogado, 335, 6, 1380⟩, -- art.211/par.unico → CPP art.538/par.2
  ⟨.revogado, 335, 6, 1423⟩, -- art.211/par.unico → CPP art.561
  ⟨.inexistente, 520, 6, 681⟩, -- art.282/par.4 → CPP art.312/par.unico
  ⟨.inexistente, 940, 5, 1264⟩, -- art.387/inc.VI → CP art.73/par.1
  ⟨.revogado, 1458, 6, 1316⟩, -- art.571/inc.II → CPP art.500
  ⟨.revogado, 1459, 6, 1377⟩, -- art.571/inc.III → CPP art.537
  ⟨.revogado, 1462, 6, 1316⟩, -- art.571/inc.VI → CPP art.500
  ⟨.revogado, 1555, 6, 962⟩, -- art.597 → CPP art.393
  ⟨.inexistente, 1631, 6, 1627⟩, -- art.625/par.3 → CPP art.624/par.unico
  ⟨.inexistente, 1680, 0, 68⟩, -- art.650/inc.I → CF art.101/inc.I/ali.g
  ⟨.inexistente, 1711, 6, 549⟩, -- art.660/par.6 → CPP art.289/par.unico
  ⟨.inexistente, 1718, 6, 549⟩, -- art.665/par.unico → CPP art.289/par.unico
  ⟨.inexistente, 1774, 5, 1123⟩, -- art.688/par.1 → CP art.37/par.3
  ⟨.inexistente, 1802, 5, 1157⟩, -- art.696/inc.I → CP art.46/par.unico
  ⟨.inexistente, 1956, 5, 1283⟩, -- art.760 → CP art.78/par.3
  ⟨.inexistente, 1957, 5, 1307⟩, -- art.761 → CP art.84/par.2
  ⟨.inexistente, 1963, 5, 1314⟩ -- art.764 → CP art.88/par.1/inc.III
  ] := by decide +kernel

/-- As falhas de numeração de `CPP`. -/
theorem num_CPP : falhasNumK lei_CPP = [] := by decide +kernel

end Direito.Kernel.Nucleo
