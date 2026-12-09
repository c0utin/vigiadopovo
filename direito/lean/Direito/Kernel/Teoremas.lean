import Direito.Kernel.Nucleo
import Direito.Corpus
import Direito.Resultados

/-!
# O corpus, pelo kernel

Todos os teoremas sobre o corpus são provados pelo kernel (`decide +kernel` ou prova), sem
`native_decide`. O kernel não lê os TSV (`Norma.ler` usa `String.splitOn`, `String.toNat?`), então
cada teorema vale primeiro sobre `corpusDe C T`, a norma que os dados gerados por
`scripts/gerar_lean.py nucleo` representam, e chega a `corpus` por duas hipóteses que
`lake exe conferir` confere em tempo de execução:

* `transcrito C T = true`: os rótulos (`Rotulo.ler`), as chaves dos grupos (`pai`) e a ordem estrita
  dos endereços e das chaves. O kernel compara textos devagar demais (12 s e 3 GB só para os 817
  endereços do CTN).
* `corpusDe C T = corpus`: `corpus` é lido dos TSV por `Norma.ler`.

O resto o kernel prova: as máscaras (`Nucleo.mascaras`), os índices (`Nucleo.indices_CT`), as pistas
da causa (`Nucleo.pistas_CT`) e as falhas de cada norma (`rem_<ID>`, `num_<ID>`, `falhas_nucleo`).
-/

namespace Direito.Kernel

open Nucleo

theorem valido (h : transcrito C T = true) : Valido C T := ⟨mascaras, indices_CT, pistas_CT, h⟩

/-- **As 82 falhas do núcleo, pelo kernel**, inteiras (tipo, norma, dispositivo, detalhe, redação
e causa), sobre a norma que os dados gerados representam. -/
theorem falhas_do_corpus_kernel (h : transcrito C T = true) :
    falhas (corpusDe C T) = falhasConhecidas := by
  rw [falhas_ponte (valido h), falhas_nucleo]

/-- A verificação do corpus dá exatamente as falhas de `Resultados.lean`. Uma nova versão de uma
norma que crie ou corrija uma falha quebra este teorema, e a lista tem de ser revista. -/
theorem falhas_do_corpus (h : transcrito C T = true) (hc : corpusDe C T = corpus) :
    falhas corpus = falhasConhecidas :=
  hc ▸ falhas_do_corpus_kernel h

/-- As 67 remissões que falham, com o que citam: (tipo, norma, dispositivo, norma citada, endereço
citado), pela ponte das remissões, sobre a norma que os dados gerados representam. -/
theorem remissoes_do_corpus_kernel (h : transcrito C T = true) :
    (corpusDe C T).flatMap (remissoesComFalha (corpusDe C T)) = remissoesNucleo := by
  rw [← remissoes_nucleo]
  unfold corpusDe
  rw [List.flatMap_map]
  apply flatMap_congr'
  intro p hp
  exact remissoes_ponte (valido h) hp

/-- O mesmo, sobre `corpus` (lido dos TSV). -/
theorem remissoes_do_corpus (h : transcrito C T = true) (hc : corpusDe C T = corpus) :
    corpus.flatMap (remissoesComFalha corpus) = remissoesNucleo :=
  hc ▸ remissoes_do_corpus_kernel h

/-! ## Os dados -/

/-- Todas as linhas dos arquivos de dados foram lidas: a norma gerada não tem linha inválida, e
`corpusDe C T = corpus` compara também as linhas inválidas. -/
theorem dados_lidos (hc : corpusDe C T = corpus) : corpus.all (·.invalidas.isEmpty) := by
  rw [← hc]
  simp [corpusDe, normaDe]

/-- Todo endereço tem um rótulo legível, então entra na verificação de numeração. -/
theorem rotulos_lidos (h : transcrito C T = true) (hc : corpusDe C T = corpus) :
    corpus.all (fun n => (rotulosInvalidos n).isEmpty) := by
  rw [← hc]
  simp only [corpusDe, List.all_map, List.all_eq_true]
  rintro ⟨L, t⟩ hp
  obtain ⟨-, -, hd, -⟩ := (valido h).lei hp
  simp only [Function.comp, rotulosInvalidos, normaDe, List.filterMap_map, List.isEmpty_iff,
    List.filterMap_eq_nil_iff]
  intro d hdm
  simp [Disp.dec, (hd d hdm).2.2.1]

/-- O tamanho do corpus. -/
theorem tamanho (hc : corpusDe C T = corpus) :
    (corpus.map (·.dispositivos.length)).sum = 23867 ∧
    (corpus.map (·.remissoes.length)).sum = 2180 := by
  rw [← hc]
  simp only [corpusDe, zip_CT, List.map_cons, List.map_nil, normaDe, List.length_map]
  decide +kernel

/-! ## Exemplos -/

/-- Um endereço que não está na tabela não é de nenhum dispositivo da norma gerada. -/
theorem buscar_fora {T : List Textos} {L : Lei} {t : Textos}
    (hd : ∀ d ∈ L.disp.flatten, d.e < t.enderecos.length) {s : String} (hs : s ∉ t.enderecos) :
    (normaDe T L t).buscar s = none := by
  simp only [Norma.buscar, normaDe, List.find?_eq_none, List.mem_map]
  rintro _ ⟨d, hdm, rfl⟩ he
  apply hs
  have : t.E d.e = s := by simpa [Disp.dec] using he
  rw [← this, Textos.E, getD_of_lt (hd d hdm)]
  exact List.getElem_mem _

/-- `buscar` na norma gerada, pelo número do endereço: existe se e só se há dispositivo com ele. -/
theorem buscar_isSome {T : List Textos} {L : Lei} {t : Textos} (hc : crescente t.enderecos = true)
    (hd : ∀ d ∈ L.disp.flatten, d.e < t.enderecos.length) {k : Nat} (hk : k < t.enderecos.length) :
    ((normaDe T L t).buscar (t.E k)).isSome = (achar L.disp.flatten k).isSome := by
  rw [buscar_dec hc hd hk]
  cases achar L.disp.flatten k <;> rfl

/-- As normas geradas são as do corpus, uma a uma. -/
theorem normas_do_corpus (hc : corpusDe C T = corpus) :
    normaDe T lei_CF txt_CF = CF ∧ normaDe T lei_ECA txt_ECA = ECA ∧
      normaDe T lei_CESP txt_CESP = CESP := by
  have := hc
  simp only [corpusDe, zip_CT, List.map_cons, List.map_nil, corpus, List.cons.injEq] at this
  exact ⟨this.1, this.2.2.2.2.2.2.2.2.2.2.1, this.2.2.2.2.2.2.2.2.2.2.2.2.2.2.1⟩

theorem lei_CF_valida (h : transcrito C T = true) :
    crescente txt_CF.enderecos = true ∧
      ∀ d ∈ lei_CF.disp.flatten, d.e < txt_CF.enderecos.length := by
  obtain ⟨hc, -, hd, -⟩ := (valido h).lei (L := lei_CF) (t := txt_CF) (by rw [zip_CT]; simp)
  exact ⟨hc, fun d h => (hd d h).1⟩

/-- CF, art. 29, XIV cita \"art. 28, parágrafo único\"; o art. 28 tem §§ 1º e 2º e nenhum
parágrafo único (EC nº 19/1998). Sobre os dados gerados. -/
theorem cf_art29_XIV_kernel (h : transcrito C T = true) :
    (normaDe T lei_CF txt_CF).buscar "art.28/par.unico" = none ∧
    ((normaDe T lei_CF txt_CF).buscar "art.28/par.1").isSome ∧
    ((normaDe T lei_CF txt_CF).buscar "art.28/par.2").isSome ∧
    (normaDe T lei_CF txt_CF).buscar "art.28/par.3" = none ∧
    ((normaDe T lei_CF txt_CF).remissoes.any fun r => r.dispositivo == "art.29/inc.XIV" &&
      r.norma == "CF" && r.alvo == "art.28/par.unico") := by
  obtain ⟨hc, hd⟩ := lei_CF_valida h
  have e1 : txt_CF.E 1858 = "art.28/par.unico" := by decide +kernel
  have e2 : txt_CF.E 1856 = "art.28/par.1" := by decide +kernel
  have e3 : txt_CF.E 1857 = "art.28/par.2" := by decide +kernel
  have hl : 1858 < txt_CF.enderecos.length := by decide +kernel
  have r : ⟨1916, 0, 1858, 12, [1858, 1856, 1855, 0]⟩ ∈ lei_CF.rem := by decide +kernel
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · rw [← e1, buscar_dec hc hd hl]
    have : achar lei_CF.disp.flatten 1858 = none := by decide +kernel
    rw [this]; rfl
  · rw [← e2, buscar_isSome hc hd (by omega)]; decide +kernel
  · rw [← e3, buscar_isSome hc hd (by omega)]; decide +kernel
  · exact buscar_fora hd (by decide +kernel)
  · refine List.any_eq_true.mpr
      ⟨Rem.dec T txt_CF ⟨1916, 0, 1858, 12, [1858, 1856, 1855, 0]⟩, List.mem_map_of_mem r, ?_⟩
    decide +kernel

/-- O mesmo, sobre a CF lida do TSV. -/
theorem cf_art29_XIV (h : transcrito C T = true) (hc : corpusDe C T = corpus) :
    CF.buscar "art.28/par.unico" = none ∧ (CF.buscar "art.28/par.1").isSome ∧
    (CF.buscar "art.28/par.2").isSome ∧ CF.buscar "art.28/par.3" = none ∧
    (CF.remissoes.any fun r => r.dispositivo == "art.29/inc.XIV" && r.norma == "CF" &&
      r.alvo == "art.28/par.unico") :=
  (normas_do_corpus hc).1 ▸ cf_art29_XIV_kernel h

/-- ECA, art. 190-A, § 1º cita \"o inciso II do § 1º deste artigo\": o § 1º não tem incisos; há
um inciso II no caput. -/
theorem eca_art190A (h : transcrito C T = true) (hc : corpusDe C T = corpus) :
    (ECA.remissoes.any fun r => r.dispositivo == "art.190-A/par.1" && r.norma == "ECA" &&
      r.alvo == "art.190-A/par.1/inc.II") ∧
    ((ECA.dispositivos.map (·.endereco)).filter (·.startsWith "art.190-A/par.1/")).isEmpty ∧
    (ECA.buscar "art.190-A/inc.II").isSome := by
  rw [← (normas_do_corpus hc).2.1]
  obtain ⟨hcr, -, hd, -⟩ := (valido h).lei (L := lei_ECA) (t := txt_ECA) (by rw [zip_CT]; simp)
  have hd' : ∀ d ∈ lei_ECA.disp.flatten, d.e < txt_ECA.enderecos.length := fun d h => (hd d h).1
  have r : ⟨475, 10, 477, 55, [477, 478, 475, 471, 0]⟩ ∈ lei_ECA.rem := by decide +kernel
  refine ⟨?_, ?_, ?_⟩
  · refine List.any_eq_true.mpr
      ⟨Rem.dec T txt_ECA ⟨475, 10, 477, 55, [477, 478, 475, 471, 0]⟩, List.mem_map_of_mem r, ?_⟩
    decide +kernel
  · -- Na tabela, só os endereços 476, 477 e 478 começam com o prefixo; nenhum dispositivo os tem.
    have hp : (txt_ECA.enderecos.zipIdx.filter
        (fun p => "art.190-A/par.1/".toList.isPrefixOf p.1.toList)).map (·.2) = [476, 477, 478] := by
      decide +kernel
    have hn : lei_ECA.disp.flatten.all (fun d => d.e != 476 && d.e != 477 && d.e != 478) := by
      decide +kernel
    simp only [List.all_eq_true, Bool.and_eq_true, bne_iff_ne, ne_eq] at hn
    simp only [normaDe, List.map_map, List.isEmpty_iff, List.filter_eq_nil_iff, List.mem_map]
    rintro _ ⟨d, hdm, rfl⟩ hs
    have hs : "art.190-A/par.1/".toList.isPrefixOf (txt_ECA.E d.e).toList = true := by
      rw [List.isPrefixOf_iff_prefix]
      exact String.startsWith_string_iff.mp (by simpa [Disp.dec] using hs)
    have hmem : (txt_ECA.E d.e, d.e) ∈ txt_ECA.enderecos.zipIdx := by
      rw [List.mem_zipIdx_iff_getElem?, Textos.E, getD_of_lt (hd' d hdm)]
      simp [hd' d hdm]
    have : d.e ∈ [476, 477, 478] := by
      rw [← hp]
      exact List.mem_map.mpr ⟨_, List.mem_filter.mpr ⟨hmem, hs⟩, rfl⟩
    obtain ⟨⟨h1, h2⟩, h3⟩ := hn d hdm
    simp at this; omega
  · have e : txt_ECA.E 473 = "art.190-A/inc.II" := by decide +kernel
    rw [← e, buscar_isSome hcr hd' (by decide +kernel)]; decide +kernel

/-- A Constituição de SP, art. 69, II, d, cita o parágrafo único do art. 169 da Constituição
Federal, que hoje tem §§ 1º a 7º (e nenhum § 8º). -/
theorem cesp_art69 (h : transcrito C T = true) (hc : corpusDe C T = corpus) :
    (CESP.remissoes.any fun r => r.dispositivo == "art.69/inc.II/ali.d" && r.norma == "CF" &&
      r.alvo == "art.169/par.unico") ∧
    CF.buscar "art.169/par.unico" = none ∧
    (CF.buscar "art.169/par.1").isSome ∧ (CF.buscar "art.169/par.7").isSome ∧
    CF.buscar "art.169/par.8" = none := by
  obtain ⟨hCF, -, hCESP⟩ := normas_do_corpus hc
  rw [← hCF, ← hCESP]
  obtain ⟨hcr, hd⟩ := lei_CF_valida h
  have r : ⟨1098, 0, 1130, 22, [1130, 1119, 1118, 0]⟩ ∈ lei_CESP.rem := by decide +kernel
  have e1 : txt_CF.E 1130 = "art.169/par.unico" := by decide +kernel
  have e2 : txt_CF.E 1119 = "art.169/par.1" := by decide +kernel
  have e3 : txt_CF.E 1129 = "art.169/par.7" := by decide +kernel
  have hl : 1130 < txt_CF.enderecos.length := by decide +kernel
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · refine List.any_eq_true.mpr
      ⟨Rem.dec T txt_CESP ⟨1098, 0, 1130, 22, [1130, 1119, 1118, 0]⟩, List.mem_map_of_mem r, ?_⟩
    decide +kernel
  · rw [← e1, buscar_dec hcr hd hl]
    have : achar lei_CF.disp.flatten 1130 = none := by decide +kernel
    rw [this]; rfl
  · rw [← e2, buscar_isSome hcr hd (by omega)]; decide +kernel
  · rw [← e3, buscar_isSome hcr hd (by omega)]; decide +kernel
  · exact buscar_fora hd (by decide +kernel)

end Direito.Kernel
