import Direito.Kernel.Nucleo
import Direito.Corpus
import Direito.Resultados

/-!
# As falhas do núcleo, pelo kernel

`Nucleo.falhas_nucleo` e os teoremas `rem_<ID>` e `num_<ID>` são provados por `decide` (o kernel
calcula; nenhum `native_decide`). Com a ponte (`Ponte.lean`), dão a lista de falhas de `falhas`,
a mesma função de `Verificacao.lean`, sobre a norma que os dados gerados representam.

O que fica de fora do kernel, e por quê:

* `transcrito C T = true`: os rótulos (`Rotulo.ler`), as chaves dos grupos e a ordem dos endereços
  usam `String.splitOn`, `String.toNat?` e comparação de textos, que o kernel não reduz (ou reduz
  devagar demais). É hipótese dos teoremas; `lake exe conferir` a confere em tempo de execução.
* `corpusDe C T = corpus`: `corpus` é lido dos TSV por `Norma.ler` (`String.splitOn`). Também
  conferido por `lake exe conferir`.
* `detalhe`, `redacao` e `causa` das falhas: textos montados com `repr` e `String.splitOn`. Ficam
  no teorema `falhas_do_corpus`, por `native_decide`.
-/

namespace Direito.Kernel

open Nucleo

/-- O que o kernel fixa de cada falha: tipo, norma e dispositivo. -/
def proj (f : Falha) : Tipo × String × String := (f.tipo, f.norma, f.onde)

/-- **As 82 falhas do núcleo, pelo kernel**, sobre a norma que os dados gerados representam. -/
theorem falhas_do_corpus_kernel (h : transcrito C T = true) :
    (falhas (corpusDe C T)).map proj = falhasConhecidas.map proj := by
  rw [show proj = fun f => (f.tipo, f.norma, f.onde) from rfl, falhas_ponte ⟨mascaras, h⟩, falhas_nucleo]
  decide +kernel

/-- O mesmo, sobre `corpus` (lido dos TSV), dado o que `lake exe conferir` confere. -/
theorem falhas_do_corpus_de (h : transcrito C T = true) (hc : corpusDe C T = corpus) :
    (falhas corpus).map proj = falhasConhecidas.map proj :=
  hc ▸ falhas_do_corpus_kernel h

/-- As remissões que falham, com o que citam: (tipo, norma, dispositivo, norma citada, endereço
citado), pela ponte das remissões. -/
theorem remissoes_do_corpus_kernel (h : transcrito C T = true) :
    (corpusDe C T).flatMap (remissoesComFalha (corpusDe C T)) =
      (C.zip T).flatMap (fun p => (falhasRemK C p.1).map (decR T p.2)) := by
  unfold corpusDe
  rw [List.flatMap_map]
  apply flatMap_congr'
  intro p hp
  exact remissoes_ponte ⟨mascaras, h⟩ hp

/-- CF, art. 29, XIV cita "art. 28, parágrafo único"; o art. 28 tem §§ 1º e 2º e nenhum
parágrafo único (EC nº 19/1998). Pelo kernel, sobre os dados gerados. -/
theorem cf_art29_XIV_kernel (h : transcrito C T = true) :
    (normaDe T lei_CF txt_CF).buscar "art.28/par.unico" = none ∧
    ((normaDe T lei_CF txt_CF).buscar "art.28/par.1").isSome ∧
    ((normaDe T lei_CF txt_CF).remissoes.any fun r =>
      r.dispositivo == "art.29/inc.XIV" && r.alvo == "art.28/par.unico") := by
  have ht : lei_CF.transcrita C T txt_CF = true :=
    (⟨mascaras, h⟩ : Valido C T).lei (by rw [zip_CT]; simp)
  obtain ⟨hc, -, hd, -⟩ := transcrita_iff.mp ht
  have hd' : ∀ d ∈ lei_CF.disp.flatten, d.e < txt_CF.enderecos.length := fun d h => (hd d h).1
  have e1 : txt_CF.E 1855 = "art.28/par.unico" := by decide +kernel
  have e2 : txt_CF.E 1853 = "art.28/par.1" := by decide +kernel
  have hl1 : 1855 < txt_CF.enderecos.length := by decide +kernel
  have hl2 : 1853 < txt_CF.enderecos.length := by decide +kernel
  have r : ⟨1913, 0, 1855, 12⟩ ∈ lei_CF.rem := by decide +kernel
  refine ⟨?_, ?_, ?_⟩
  · rw [← e1, buscar_dec hc hd' hl1]
    have : achar lei_CF.disp.flatten 1855 = none := by decide +kernel
    rw [this]; rfl
  · rw [← e2, buscar_dec hc hd' hl2]
    have : (achar lei_CF.disp.flatten 1853).isSome = true := by decide +kernel
    cases hx : achar lei_CF.disp.flatten 1853 <;> simp_all
  · refine List.any_eq_true.mpr ⟨Rem.dec T txt_CF ⟨1913, 0, 1855, 12⟩, List.mem_map_of_mem r, ?_⟩
    decide +kernel

end Direito.Kernel
