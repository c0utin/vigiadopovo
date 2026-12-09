import Direito.Kernel.Nucleo.Leis

/-! Gerado por `scripts/gerar_lean.py`; não edite. -/

set_option maxRecDepth 8192

namespace Direito.Kernel.Nucleo

/-- As remissões do texto vigente de `CPP` que falham (dispositivo → norma e endereço citados). -/
theorem rem_CPP : falhasRemK C lei_CPP = [
  ⟨.inexistente, 902, 6, 389, 13, [389, 387, 386, 0]⟩, -- art.38/par.1 → CPP art.24/par.unico
  ⟨.revogado, 1983, 5, 1181, 26, []⟩, -- art.77/inc.II → CP art.51/par.1
  ⟨.inexistente, 97, 5, 1269, 35, [1269, 1270, 1268, 1267, 0]⟩, -- art.131/inc.II → CP art.74/inc.II/ali.b
  ⟨.revogado, 336, 6, 1381, 53, []⟩, -- art.211/par.unico → CPP art.538/par.2
  ⟨.revogado, 336, 6, 1424, 54, []⟩, -- art.211/par.unico → CPP art.561
  ⟨.inexistente, 521, 6, 682, 64, [682, 674, 673, 0]⟩, -- art.282/par.4 → CPP art.312/par.unico
  ⟨.inexistente, 941, 5, 1266, 85, [1266, 1266, 1265, 0]⟩, -- art.387/inc.VI → CP art.73/par.1
  ⟨.revogado, 1459, 6, 1317, 122, []⟩, -- art.571/inc.II → CPP art.500
  ⟨.revogado, 1460, 6, 1378, 123, []⟩, -- art.571/inc.III → CPP art.537
  ⟨.revogado, 1463, 6, 1317, 122, []⟩, -- art.571/inc.VI → CPP art.500
  ⟨.revogado, 1556, 6, 963, 134, []⟩, -- art.597 → CPP art.393
  ⟨.inexistente, 1632, 6, 1628, 142, [1628, 1625, 1622, 0]⟩, -- art.625/par.3 → CPP art.624/par.unico
  ⟨.inexistente, 1681, 0, 70, 144, [70, 71, 69, 68, 0]⟩, -- art.650/inc.I → CF art.101/inc.I/ali.g
  ⟨.inexistente, 1712, 6, 550, 145, [550, 547, 539, 0]⟩, -- art.660/par.6 → CPP art.289/par.unico
  ⟨.inexistente, 1719, 6, 550, 145, [550, 547, 539, 0]⟩, -- art.665/par.unico → CPP art.289/par.unico
  ⟨.inexistente, 1775, 5, 1125, 150, [1125, 1124, 1123, 0]⟩, -- art.688/par.1 → CP art.37/par.3
  ⟨.inexistente, 1803, 5, 1159, 151, [1159, 1155, 1154, 0]⟩, -- art.696/inc.I → CP art.46/par.unico
  ⟨.inexistente, 1957, 5, 1287, 167, [1287, 1282, 1281, 0]⟩, -- art.760 → CP art.78/par.3
  ⟨.inexistente, 1958, 5, 1312, 168, [1312, 1311, 1310, 0]⟩, -- art.761 → CP art.84/par.2
  ⟨.inexistente, 1964, 5, 1320, 169, [1320, 1321, 1319, 1318, 0]⟩ -- art.764 → CP art.88/par.1/inc.III
  ] := by decide +kernel

/-- As falhas de numeração de `CPP`. -/
theorem num_CPP : falhasNumK lei_CPP = [] := by decide +kernel

end Direito.Kernel.Nucleo
