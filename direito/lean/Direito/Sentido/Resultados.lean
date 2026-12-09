-- Gerado por `lake exe sentido lean`. Não edite.
import Direito.Sentido.Dados

namespace Direito.Sentido

theorem votacoes_length : votacoes.length = 3118 := by decide +kernel

/-- Votações em que a leitura do Vigia não dá o resultado que o registro declara. (2) -/
theorem divergencias_vigia : divergencias vigia votacoes =
    [317, 3060] := by
  decide +kernel
  -- 317: 2236326-19
  -- 3060: 2613731-65

theorem divergencias_vigia_iff (j : Nat) (v : Votacao) (hv : votacoes[j]? = some v) :
    diverge vigia v = true ↔ j ∈ [317, 3060] := by
  rw [← divergencias_vigia]
  exact (mem_posicoes_zero _ _ _ _ hv).symm

/-- Votações cujo resultado muda em alguma das 12 leituras. (9) -/
theorem muda_com_qualquer_leitura : mudaCom leituras votacoes =
    [85, 192, 304, 313, 602, 979, 1209, 1940, 2311] := by
  decide +kernel
  -- 85: 2190237-111
  -- 192: 2204056-138
  -- 304: 2207613-195
  -- 313: 2165194-100
  -- 602: 2260433-167
  -- 979: 2271124-70
  -- 1209: 2288389-117
  -- 1940: 26946-99
  -- 2311: 2399598-70

theorem muda_com_qualquer_leitura_iff (j : Nat) (v : Votacao) (hv : votacoes[j]? = some v) :
    muda leituras v = true ↔ j ∈ [85, 192, 304, 313, 602, 979, 1209, 1940, 2311] := by
  rw [← muda_com_qualquer_leitura]
  exact (mem_posicoes_zero _ _ _ _ hv).symm

/-- Votações cujo resultado muda se valer o painel em vez da contagem proclamada. (3) -/
theorem muda_com_fonte : mudaCom outraFonte votacoes =
    [313, 979, 2311] := by
  decide +kernel
  -- 313: 2165194-100
  -- 979: 2271124-70
  -- 2311: 2399598-70

theorem muda_com_fonte_iff (j : Nat) (v : Votacao) (hv : votacoes[j]? = some v) :
    muda outraFonte v = true ↔ j ∈ [313, 979, 2311] := by
  rw [← muda_com_fonte]
  exact (mem_posicoes_zero _ _ _ _ hv).symm

/-- Votações cujo resultado muda se o quórum não contar o Presidente, ou contar a obstrução. (4) -/
theorem muda_com_presenca : mudaCom outraPresenca votacoes =
    [85, 192, 304, 602] := by
  decide +kernel
  -- 85: 2190237-111
  -- 192: 2204056-138
  -- 304: 2207613-195
  -- 602: 2260433-167

theorem muda_com_presenca_iff (j : Nat) (v : Votacao) (hv : votacoes[j]? = some v) :
    muda outraPresenca v = true ↔ j ∈ [85, 192, 304, 602] := by
  rw [← muda_com_presenca]
  exact (mem_posicoes_zero _ _ _ _ hv).symm

/-- Votações cujo resultado muda se a maioria for sobre todos os votantes. (2) -/
theorem muda_com_maioria : mudaCom outraMaioria votacoes =
    [1209, 1940] := by
  decide +kernel
  -- 1209: 2288389-117
  -- 1940: 26946-99

theorem muda_com_maioria_iff (j : Nat) (v : Votacao) (hv : votacoes[j]? = some v) :
    muda outraMaioria v = true ↔ j ∈ [1209, 1940] := by
  rw [← muda_com_maioria]
  exact (mem_posicoes_zero _ _ _ _ hv).symm

/-- Votações com mais Sim do que Não, com quórum, que caem por exigir maioria qualificada. (31) -/
theorem vencidas_pelo_quorum : vencidasPeloQuorum votacoes =
    [123, 317, 426, 704, 763, 1117, 1230, 1239, 1331, 1345, 1357, 1411, 1548, 1614, 1734, 1863, 1936, 2052, 2173, 2207, 2208, 2242, 2244, 2250, 2277, 2349, 2513, 2803, 2874, 2952, 3095] := by
  decide +kernel
  -- 123: 2192459-640
  -- 317: 2236326-19
  -- 426: 2247459-6
  -- 704: 2265599-15
  -- 763: 2272137-129
  -- 1117: 2220292-229
  -- 1230: 2292163-97
  -- 1239: 2292163-139
  -- 1331: 2275537-128
  -- 1345: 2203957-123
  -- 1357: 2293449-191
  -- 1411: 2211506-10
  -- 1548: 2237876-180
  -- 1614: 2171314-10
  -- 1734: 2312948-92
  -- 1863: 2325355-13
  -- 1936: 2341582-8
  -- 2052: 2196833-395
  -- 2173: 2393997-9
  -- 2207: 2357898-11
  -- 2208: 2408125-7
  -- 2242: 259094-172
  -- 2244: 259094-179
  -- 2250: 259094-199
  -- 2277: 2418084-8
  -- 2349: 2319364-20
  -- 2513: 2461217-7
  -- 2803: 2270800-165
  -- 2874: 2579999-8
  -- 2952: 2525122-81
  -- 3095: 2236186-60

theorem vencidas_pelo_quorum_iff (j : Nat) (v : Votacao) (hv : votacoes[j]? = some v) :
    vencida v = true ↔ j ∈ [123, 317, 426, 704, 763, 1117, 1230, 1239, 1331, 1345, 1357, 1411, 1548, 1614, 1734, 1863, 1936, 2052, 2173, 2207, 2208, 2242, 2244, 2250, 2277, 2349, 2513, 2803, 2874, 2952, 3095] := by
  rw [← vencidas_pelo_quorum]
  exact (mem_posicoes_zero _ _ _ _ hv).symm

end Direito.Sentido
