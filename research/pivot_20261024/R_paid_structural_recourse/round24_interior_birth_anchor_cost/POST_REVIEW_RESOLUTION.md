# R24　正式复核修正记录

唯一一次独立非作者复核给出 PASS_FULL_NEGATIVE。原始报告封存在 INDEPENDENT_REVIEW.md。

唯一必改项 R24-C1 涉及中文摘要第 5 行。前 t 个强制单位批次都保留此前的公共切口，一个旧切口和两个目标切口仅指该步交换链中的独有切口。质量超过 1/4 的是三个重组。修订后的段落与复核报告逐字相同。主证明、三份作者附录及四份早期原件均与送审稿逐字节一致。

必改事项 1 项，已闭合 1 项，待修正 0 项。另三份状态文件记录复核完成。下列记录绑定全部四份变更文件的实际改前与改后字节、精确统一差异和从零起算的字节替换位置，并列出其余十六份送审原件。

```json
{
  "task_id": "P09-R24-INTERIOR-BIRTH-ANCHOR-COST",
  "captured_utc": "2026-11-06T19:32:17.562214+00:00",
  "review_archive_sha256": "a9d4045c8ec12aefe6f40c7321227519905faaf4af3e3eefcd6bc348df04c8d6",
  "original_report": {
    "path": "INDEPENDENT_REVIEW.md",
    "bytes": 14169,
    "sha256": "e3987b433762fa70af10e24be1cfeed83f5365d351b75bfff271fa4ad2c6ea13"
  },
  "formal_verdict": "PASS_FULL_NEGATIVE",
  "formal_review_count": 1,
  "author_stage_file_revisions": 0,
  "required_corrections": 1,
  "resolved_corrections": 1,
  "outstanding_corrections": 0,
  "optional_changes_requested": 0,
  "R24_C1": {
    "path": "RESULT_ZH.md",
    "line": 5,
    "category": "minor summary scope",
    "old": "构造用三个等规模重组和 t 个外围组。精确解每增加一格，按左右交替的顺序剥去一个外围组，同时改变中央重组的归属。原整数乘性弦规则强制证书逐步执行。每个收费阶段只有一个旧切口、两个目标切口。在一个目标切口出生，旧 token 就要越过整个中央组；在另一个出生，就要越过同侧的整个重组。每组质量超过 1/4。这些费用都发生在同一份证书上，逐次累加。",
    "required_and_applied": "构造用三个等规模重组和 t 个外围组。精确解在前 t 个单位阶段左右交替地剥去一个外围组，中央重组随之换边。原整数乘性弦迫使证书逐级经过这些阶段。每一步都保留此前的公共切口，唯一一条交换链含一个仅属旧分区的切口和两个仅属目标分区的切口。无论选择哪个目标切口出生，旧 token 都必须越过中央重组或当步同侧的重组。三个重组的质量各超过 1/4，同一份证书逐次支付这 t 笔费用。"
  },
  "changes": [
    {
      "path": "RESULT_ZH.md",
      "reason": "R24-C1 and review closure",
      "before": {
        "bytes": 1391,
        "sha256": "ebffcfb623ba1004ee2d208f90332deee3e60193e98861409ceabc91fc1e9fbd",
        "base64": "IyBSMjTjgIDlrozmlbTlkKblrprnu5PmnpwKCuWNs+S9v+WFgeiuuOWcqOS6pOaNoumTvueahOS7u+S4gOebruagh+WIh+WPo+WHuueUn++8jOeyvuehrumUmueCueeahOe0r+iuoeWunumZheaQrOi/kOS7jeWPr+aXoOeVjOOAguWvueS7u+aEj+aVtOaVsCB04omlMu+8jOWtmOWcqOS4gOS4quS4peagvOacieW6j+eahOaciemZkOetieadg+a6kO+8jOWcqOWQjOS4gOeyvuW6puS4i++8jOS4gOajteWbuuWumue6r+WIhuijguagkeS7juWuuemHjyAyIOiHsyBO4oiSMSDnmoTlhajpg6jovpPlh7rpg73ovr7moIfvvIzogIzmr4/ku73lrozmlbTnsr7noa7plJrngrnor4HkuablnYfpobvmkKzov5DotoXov4cgdC80IOeahOWOn+Wni+i0qOmHj+OAggoK5p6E6YCg55So5LiJ5Liq562J6KeE5qih6YeN57uE5ZKMIHQg5Liq5aSW5Zu057uE44CC57K+56Gu6Kej5q+P5aKe5Yqg5LiA5qC877yM5oyJ5bem5Y+z5Lqk5pu/55qE6aG65bqP5Yml5Y675LiA5Liq5aSW5Zu057uE77yM5ZCM5pe25pS55Y+Y5Lit5aSu6YeN57uE55qE5b2S5bGe44CC5Y6f5pW05pWw5LmY5oCn5bym6KeE5YiZ5by65Yi26K+B5Lmm6YCQ5q2l5omn6KGM44CC5q+P5Liq5pS26LS56Zi25q615Y+q5pyJ5LiA5Liq5pen5YiH5Y+j44CB5Lik5Liq55uu5qCH5YiH5Y+j44CC5Zyo5LiA5Liq55uu5qCH5YiH5Y+j5Ye655Sf77yM5penIHRva2VuIOWwseimgei2iui/h+aVtOS4quS4reWkrue7hO+8m+WcqOWPpuS4gOS4quWHuueUn++8jOWwseimgei2iui/h+WQjOS+p+eahOaVtOS4qumHjee7hOOAguavj+e7hOi0qOmHj+i2hei/hyAxLzTjgILov5nkupvotLnnlKjpg73lj5HnlJ/lnKjlkIzkuIDku73or4HkuabkuIrvvIzpgJDmrKHntK/liqDjgIIKCuaKiuS4reWkrumHjee7hOS4gOebtOeVmeWcqOWPs+iDnu+8jOWPpuacieS4gOajteWPqumcgOWJpeemu+WkluWbtOe7hOeahOe6ryBTIOagkeOAguWug+S4jueyvuehruino+eahOmjjumZqeW3ruWPr+S7peWwj+S6juWOn+eyvuW6puS9memHj++8jOacgOWQjuWIhuW8gOS9meS4i+S4pOe7hO+8jOS+v+iDveS7jui/meS4quWunumZheeKtuaAgee7p+e7ree7huWIhuiHsyBO4oiSMeOAgui/meS4quingeivgeWSjOaQrOi/kOS4i+eVjOS9v+eUqOWQjOS4gOa6kOOAgeWQjOS4gOeyvuW6puWPiuWOn+mdnui/nue7rSBhdC1tb3N0IOacgOS8mOWAvOOAggoK57K+5bqmIM61X3Qg6ZqPIHQg6LaL6Zu244CC5Zu65a6a57K+5bqm5LiL5piv5ZCm5LuN5Lya5Y+R5pWj77yM5Lul5Y+K5Y6f5a6M5pW05Zub5qyh5qC544CB5bmz5pa55qC56LS555So6Zeu6aKY77yM5LuN5byA5pS+44CC5Li76K+B5piO6KeBIFRIRU9SWS5tZOOAguW9k+WJjeS4uueos+WumumAgeWuoeeov++8jOeLrOeri+mdnuS9nOiAheato+W8j+WkjeaguOW+hei/m+ihjOOAggo="
      },
      "after": {
        "bytes": 1526,
        "sha256": "35566b6881b43ffa8b24f504c993df8ef917c6426f689fd3318a02c74f36c232",
        "base64": "IyBSMjTjgIDlrozmlbTlkKblrprnu5PmnpwKCuWNs+S9v+WFgeiuuOWcqOS6pOaNoumTvueahOS7u+S4gOebruagh+WIh+WPo+WHuueUn++8jOeyvuehrumUmueCueeahOe0r+iuoeWunumZheaQrOi/kOS7jeWPr+aXoOeVjOOAguWvueS7u+aEj+aVtOaVsCB04omlMu+8jOWtmOWcqOS4gOS4quS4peagvOacieW6j+eahOaciemZkOetieadg+a6kO+8jOWcqOWQjOS4gOeyvuW6puS4i++8jOS4gOajteWbuuWumue6r+WIhuijguagkeS7juWuuemHjyAyIOiHsyBO4oiSMSDnmoTlhajpg6jovpPlh7rpg73ovr7moIfvvIzogIzmr4/ku73lrozmlbTnsr7noa7plJrngrnor4HkuablnYfpobvmkKzov5DotoXov4cgdC80IOeahOWOn+Wni+i0qOmHj+OAggoK5p6E6YCg55So5LiJ5Liq562J6KeE5qih6YeN57uE5ZKMIHQg5Liq5aSW5Zu057uE44CC57K+56Gu6Kej5Zyo5YmNIHQg5Liq5Y2V5L2N6Zi25q615bem5Y+z5Lqk5pu/5Zyw5Yml5Y675LiA5Liq5aSW5Zu057uE77yM5Lit5aSu6YeN57uE6ZqP5LmL5o2i6L6544CC5Y6f5pW05pWw5LmY5oCn5bym6L+r5L2/6K+B5Lmm6YCQ57qn57uP6L+H6L+Z5Lqb6Zi25q6144CC5q+P5LiA5q2l6YO95L+d55WZ5q2k5YmN55qE5YWs5YWx5YiH5Y+j77yM5ZSv5LiA5LiA5p2h5Lqk5o2i6ZO+5ZCr5LiA5Liq5LuF5bGe5pen5YiG5Yy655qE5YiH5Y+j5ZKM5Lik5Liq5LuF5bGe55uu5qCH5YiG5Yy655qE5YiH5Y+j44CC5peg6K666YCJ5oup5ZOq5Liq55uu5qCH5YiH5Y+j5Ye655Sf77yM5penIHRva2VuIOmDveW/hemhu+i2iui/h+S4reWkrumHjee7hOaIluW9k+atpeWQjOS+p+eahOmHjee7hOOAguS4ieS4qumHjee7hOeahOi0qOmHj+WQhOi2hei/hyAxLzTvvIzlkIzkuIDku73or4HkuabpgJDmrKHmlK/ku5jov5kgdCDnrJTotLnnlKjjgIIKCuaKiuS4reWkrumHjee7hOS4gOebtOeVmeWcqOWPs+iDnu+8jOWPpuacieS4gOajteWPqumcgOWJpeemu+WkluWbtOe7hOeahOe6ryBTIOagkeOAguWug+S4jueyvuehruino+eahOmjjumZqeW3ruWPr+S7peWwj+S6juWOn+eyvuW6puS9memHj++8jOacgOWQjuWIhuW8gOS9meS4i+S4pOe7hO+8jOS+v+iDveS7jui/meS4quWunumZheeKtuaAgee7p+e7ree7huWIhuiHsyBO4oiSMeOAgui/meS4quingeivgeWSjOaQrOi/kOS4i+eVjOS9v+eUqOWQjOS4gOa6kOOAgeWQjOS4gOeyvuW6puWPiuWOn+mdnui/nue7rSBhdC1tb3N0IOacgOS8mOWAvOOAggoK57K+5bqmIM61X3Qg6ZqPIHQg6LaL6Zu244CC5Zu65a6a57K+5bqm5LiL5piv5ZCm5LuN5Lya5Y+R5pWj77yM5Lul5Y+K5Y6f5a6M5pW05Zub5qyh5qC544CB5bmz5pa55qC56LS555So6Zeu6aKY77yM5LuN5byA5pS+44CC5Li76K+B5piO6KeBIFRIRU9SWS5tZOOAguWUr+S4gOS4gOasoeeLrOeri+mdnuS9nOiAheWkjeaguOmAmui/h+S6huWQpuWumue7k+iuuuOAguS+neWOn+aKpeWRiu+8jOaRmOimgeW3suaYjuehruWJjSB0IOaJueeahOWFrOWFseWIh+WPo+OAgeS6pOaNoumTvueLrOacieWIh+WPo+WPiuS4ieS4qumHjee7hOeahOi0qOmHj+OAggo="
      },
      "splice": {
        "offset_bytes": 429,
        "removed_base64": "5q+P5aKe5Yqg5LiA5qC877yM5oyJ5bem5Y+z5Lqk5pu/55qE6aG65bqP5Yml5Y675LiA5Liq5aSW5Zu057uE77yM5ZCM5pe25pS55Y+Y5Lit5aSu6YeN57uE55qE5b2S5bGe44CC5Y6f5pW05pWw5LmY5oCn5bym6KeE5YiZ5by65Yi26K+B5Lmm6YCQ5q2l5omn6KGM44CC5q+P5Liq5pS26LS56Zi25q615Y+q5pyJ5LiA5Liq5pen5YiH5Y+j44CB5Lik5Liq55uu5qCH5YiH5Y+j44CC5Zyo5LiA5Liq55uu5qCH5YiH5Y+j5Ye655Sf77yM5penIHRva2VuIOWwseimgei2iui/h+aVtOS4quS4reWkrue7hO+8m+WcqOWPpuS4gOS4quWHuueUn++8jOWwseimgei2iui/h+WQjOS+p+eahOaVtOS4qumHjee7hOOAguavj+e7hOi0qOmHj+i2hei/hyAxLzTjgILov5nkupvotLnnlKjpg73lj5HnlJ/lnKjlkIzkuIDku73or4HkuabkuIrvvIzpgJDmrKHntK/liqDjgIIKCuaKiuS4reWkrumHjee7hOS4gOebtOeVmeWcqOWPs+iDnu+8jOWPpuacieS4gOajteWPqumcgOWJpeemu+WkluWbtOe7hOeahOe6ryBTIOagkeOAguWug+S4jueyvuehruino+eahOmjjumZqeW3ruWPr+S7peWwj+S6juWOn+eyvuW6puS9memHj++8jOacgOWQjuWIhuW8gOS9meS4i+S4pOe7hO+8jOS+v+iDveS7jui/meS4quWunumZheeKtuaAgee7p+e7ree7huWIhuiHsyBO4oiSMeOAgui/meS4quingeivgeWSjOaQrOi/kOS4i+eVjOS9v+eUqOWQjOS4gOa6kOOAgeWQjOS4gOeyvuW6puWPiuWOn+mdnui/nue7rSBhdC1tb3N0IOacgOS8mOWAvOOAggoK57K+5bqmIM61X3Qg6ZqPIHQg6LaL6Zu244CC5Zu65a6a57K+5bqm5LiL5piv5ZCm5LuN5Lya5Y+R5pWj77yM5Lul5Y+K5Y6f5a6M5pW05Zub5qyh5qC544CB5bmz5pa55qC56LS555So6Zeu6aKY77yM5LuN5byA5pS+44CC5Li76K+B5piO6KeBIFRIRU9SWS5tZOOAguW9k+WJjeS4uueos+WumumAgeWuoeeov++8jOeLrOeri+mdnuS9nOiAheato+W8j+WkjeaguOW+hei/m+ihjA==",
        "inserted_base64": "5Zyo5YmNIHQg5Liq5Y2V5L2N6Zi25q615bem5Y+z5Lqk5pu/5Zyw5Yml5Y675LiA5Liq5aSW5Zu057uE77yM5Lit5aSu6YeN57uE6ZqP5LmL5o2i6L6544CC5Y6f5pW05pWw5LmY5oCn5bym6L+r5L2/6K+B5Lmm6YCQ57qn57uP6L+H6L+Z5Lqb6Zi25q6144CC5q+P5LiA5q2l6YO95L+d55WZ5q2k5YmN55qE5YWs5YWx5YiH5Y+j77yM5ZSv5LiA5LiA5p2h5Lqk5o2i6ZO+5ZCr5LiA5Liq5LuF5bGe5pen5YiG5Yy655qE5YiH5Y+j5ZKM5Lik5Liq5LuF5bGe55uu5qCH5YiG5Yy655qE5YiH5Y+j44CC5peg6K666YCJ5oup5ZOq5Liq55uu5qCH5YiH5Y+j5Ye655Sf77yM5penIHRva2VuIOmDveW/hemhu+i2iui/h+S4reWkrumHjee7hOaIluW9k+atpeWQjOS+p+eahOmHjee7hOOAguS4ieS4qumHjee7hOeahOi0qOmHj+WQhOi2hei/hyAxLzTvvIzlkIzkuIDku73or4HkuabpgJDmrKHmlK/ku5jov5kgdCDnrJTotLnnlKjjgIIKCuaKiuS4reWkrumHjee7hOS4gOebtOeVmeWcqOWPs+iDnu+8jOWPpuacieS4gOajteWPqumcgOWJpeemu+WkluWbtOe7hOeahOe6ryBTIOagkeOAguWug+S4jueyvuehruino+eahOmjjumZqeW3ruWPr+S7peWwj+S6juWOn+eyvuW6puS9memHj++8jOacgOWQjuWIhuW8gOS9meS4i+S4pOe7hO+8jOS+v+iDveS7jui/meS4quWunumZheeKtuaAgee7p+e7ree7huWIhuiHsyBO4oiSMeOAgui/meS4quingeivgeWSjOaQrOi/kOS4i+eVjOS9v+eUqOWQjOS4gOa6kOOAgeWQjOS4gOeyvuW6puWPiuWOn+mdnui/nue7rSBhdC1tb3N0IOacgOS8mOWAvOOAggoK57K+5bqmIM61X3Qg6ZqPIHQg6LaL6Zu244CC5Zu65a6a57K+5bqm5LiL5piv5ZCm5LuN5Lya5Y+R5pWj77yM5Lul5Y+K5Y6f5a6M5pW05Zub5qyh5qC544CB5bmz5pa55qC56LS555So6Zeu6aKY77yM5LuN5byA5pS+44CC5Li76K+B5piO6KeBIFRIRU9SWS5tZOOAguWUr+S4gOS4gOasoeeLrOeri+mdnuS9nOiAheWkjeaguOmAmui/h+S6huWQpuWumue7k+iuuuOAguS+neWOn+aKpeWRiu+8jOaRmOimgeW3suaYjuehruWJjSB0IOaJueeahOWFrOWFseWIh+WPo+OAgeS6pOaNoumTvueLrOacieWIh+WPo+WPiuS4ieS4qumHjee7hOeahOi0qOmHjw=="
      },
      "unified_diff": "--- review/RESULT_ZH.md\n+++ final/RESULT_ZH.md\n@@ -2,8 +2,8 @@\n \n 即使允许在交换链的任一目标切口出生，精确锚点的累计实际搬运仍可无界。对任意整数 t≥2，存在一个严格有序的有限等权源，在同一精度下，一棵固定纯分裂树从容量 2 至 N−1 的全部输出都达标，而每份完整精确锚点证书均须搬运超过 t/4 的原始质量。\n \n-构造用三个等规模重组和 t 个外围组。精确解每增加一格，按左右交替的顺序剥去一个外围组，同时改变中央重组的归属。原整数乘性弦规则强制证书逐步执行。每个收费阶段只有一个旧切口、两个目标切口。在一个目标切口出生，旧 token 就要越过整个中央组；在另一个出生，就要越过同侧的整个重组。每组质量超过 1/4。这些费用都发生在同一份证书上，逐次累加。\n+构造用三个等规模重组和 t 个外围组。精确解在前 t 个单位阶段左右交替地剥去一个外围组，中央重组随之换边。原整数乘性弦迫使证书逐级经过这些阶段。每一步都保留此前的公共切口，唯一一条交换链含一个仅属旧分区的切口和两个仅属目标分区的切口。无论选择哪个目标切口出生，旧 token 都必须越过中央重组或当步同侧的重组。三个重组的质量各超过 1/4，同一份证书逐次支付这 t 笔费用。\n \n 把中央重组一直留在右胞，另有一棵只需剥离外围组的纯 S 树。它与精确解的风险差可以小于原精度余量，最后分开余下两组，便能从这个实际状态继续细分至 N−1。这个见证和搬运下界使用同一源、同一精度及原非连续 at-most 最优值。\n \n-精度 ε_t 随 t 趋零。固定精度下是否仍会发散，以及原完整四次根、平方根费用问题，仍开放。主证明见 THEORY.md。当前为稳定送审稿，独立非作者正式复核待进行。\n+精度 ε_t 随 t 趋零。固定精度下是否仍会发散，以及原完整四次根、平方根费用问题，仍开放。主证明见 THEORY.md。唯一一次独立非作者复核通过了否定结论。依原报告，摘要已明确前 t 批的公共切口、交换链独有切口及三个重组的质量。\n"
    },
    {
      "path": "FAILED.md",
      "reason": "Administrative review closure",
      "before": {
        "bytes": 921,
        "sha256": "2a968049ce61d651ac3e5d78caa6595b9b15d22dc52ab48c58dea6a9d3bdc001",
        "base64": "IyBSMjTjgIDlsJ3or5XkuI7lpLHotKXorrDlvZUKCuS4iemHjee7hOS6pOabv+WJpeemu+e7meWHuuS6huacrOi9ruWGu+e7k+WQpuWumue7iOeCueeahOS9nOiAheivgeaYjuOAguaXpyBSMjMg55qE56uv54K55pS26LS55LiL55WM5rKh5pyJ55So5LqO5omp5aSn5ZCO55qE57G744CC5b2T5YmN5pyJ5LiA5Lu956iz5a6a6YCB5a6h56i/77yM5q2j5byP6Z2e5L2c6ICF5aSN5qC45b6F6L+b6KGM44CCCgpFQVJMWV9ORUdBVElWRS5tZCDkuK3ku47lkIzkuIDnq6/mianlsZXnmoTnm7jpgrvphY3lr7nmlrnmoYjlj6rkuqfnlJ/kuIDkuKrliY3nvIDmnIDlsI/lgLzvvIzkuI3og73mja7mraTlvLrliLbmnJ3lkJHpgJDmraXnv7vovazjgILljbPkvb/kuKTnq6/kuqTmm7/mianlsZXvvIzor6XmlrnmoYjku43nvLropobnm5bnspflrrnph4/nmoTlkIzkuIDmo7XmoJHjgILmnKzova7mlLnnlKjkuInph43nu4TmnoTpgKDjgIJFQVJMWV9VUFBFUi5tZCDnmoTmjInliIflj6Pnp6nmr5TovoPnu5nlh7rkuIDkuKrku6XntK/orqHot53nprvkuLrmnaHku7bnmoTkuIrnlYzvvJvpo47pmanov5HkvLzmnKzouqvkuI3og73kv53or4Hor6Xot53nprvlj6/msYLlkozjgIJBVVRIT1JfVVBQRVIubWQg56ysIDQg6IqC5L+d55WZ5YW257K+56Gu6YCC55So6IyD5Zu044CCCgrnp5HlrablpLHotKXmlrDlop4gMO+8jOi/kOihjOaVhemanOaWsOWiniAw77yM5L2c6ICF6Zi25q615paH5Lu25L+u6K6iIDDjgILmsqHmnInlj5HnlJ/np5Hlrablrp7kvovmiJborq3nu4Pov5DooYzjgILmnInpmZDmupDlrZjlnKjmgKfjgIHmlbDlgLzlj5HnjrDmiJDmnKzjgIHlm7rlrprnsr7luqbpl67popjku6Xlj4rlrp7pmYXnvZHnu5znmoTotKjph4/kuI7op4TmqKHliIbliKvorrDlvZXjgILmnKzova7lrozmiJDlkI7kuqTljY/osIPmjqXmlLbjgIIK"
      },
      "after": {
        "bytes": 1057,
        "sha256": "f39fc70a500775b67d79b34fb34540e66710d5276b8c86312211572ac4bc6b78",
        "base64": "IyBSMjTjgIDlsJ3or5XkuI7lpLHotKXorrDlvZUKCuS4iemHjee7hOS6pOabv+WJpeemu+e7meWHuuS6huacrOi9ruWGu+e7k+WQpuWumue7iOeCueeahOS9nOiAheivgeaYjuOAguaXpyBSMjMg55qE56uv54K55pS26LS55LiL55WM5rKh5pyJ55So5LqO5omp5aSn5ZCO55qE57G744CC5ZSv5LiA5LiA5qyh54us56uL6Z2e5L2c6ICF5aSN5qC46KOB5a6aIFBBU1NfRlVMTF9ORUdBVElWReOAguS4reaWh+aRmOimgeacieS4gOmhueiMg+WbtOihqOi/sOmhu+S/ruato++8iFIyNC1DMe+8ie+8jOW3suaMieWOn+aKpeWRiumAkOWtl+iQveWunuOAguS4u+ivgeaYjuS4juWFrOW8j+WcqOmAgeWuoeaXtuW3sue7meWHuuato+ehruiMg+WbtOOAggoKRUFSTFlfTkVHQVRJVkUubWQg5Lit5LuO5ZCM5LiA56uv5omp5bGV55qE55u46YK76YWN5a+55pa55qGI5Y+q5Lqn55Sf5LiA5Liq5YmN57yA5pyA5bCP5YC877yM5LiN6IO95o2u5q2k5by65Yi25pyd5ZCR6YCQ5q2l57+76L2s44CC5Y2z5L2/5Lik56uv5Lqk5pu/5omp5bGV77yM6K+l5pa55qGI5LuN57y66KaG55uW57KX5a656YeP55qE5ZCM5LiA5qO15qCR44CC5pys6L2u5pS555So5LiJ6YeN57uE5p6E6YCg44CCRUFSTFlfVVBQRVIubWQg55qE5oyJ5YiH5Y+j56ep5q+U6L6D57uZ5Ye65LiA5Liq5Lul57Sv6K6h6Led56a75Li65p2h5Lu255qE5LiK55WM77yb6aOO6Zmp6L+R5Ly85pys6Lqr5LiN6IO95L+d6K+B6K+l6Led56a75Y+v5rGC5ZKM44CCQVVUSE9SX1VQUEVSLm1kIOesrCA0IOiKguS/neeVmeWFtueyvuehrumAgueUqOiMg+WbtOOAggoK56eR5a2m5aSx6LSl5paw5aKeIDDvvIzov5DooYzmlYXpmpzmlrDlop4gMO+8jOS9nOiAhemYtuauteaWh+S7tuS/ruiuoiAw44CC5rKh5pyJ5Y+R55Sf56eR5a2m5a6e5L6L5oiW6K6t57uD6L+Q6KGM44CC5pyJ6ZmQ5rqQ5a2Y5Zyo5oCn44CB5pWw5YC85Y+R546w5oiQ5pys44CB5Zu65a6a57K+5bqm6Zeu6aKY5Lul5Y+K5a6e6ZmF572R57uc55qE6LSo6YeP5LiO6KeE5qih5YiG5Yir6K6w5b2V44CC5pys6L2u5a6M5oiQ5ZCO5Lqk5Y2P6LCD5o6l5pS244CCCg=="
      },
      "splice": {
        "offset_bytes": 163,
        "removed_base64": "vZPliY3mnInkuIDku73nqLPlrprpgIHlrqHnqL/vvIzmraPlvI/pnZ7kvZzogIXlpI3moLjlvoXov5vooYw=",
        "inserted_base64": "lK/kuIDkuIDmrKHni6znq4vpnZ7kvZzogIXlpI3moLjoo4HlrpogUEFTU19GVUxMX05FR0FUSVZF44CC5Lit5paH5pGY6KaB5pyJ5LiA6aG56IyD5Zu06KGo6L+w6aG75L+u5q2j77yIUjI0LUMx77yJ77yM5bey5oyJ5Y6f5oql5ZGK6YCQ5a2X6JC95a6e44CC5Li76K+B5piO5LiO5YWs5byP5Zyo6YCB5a6h5pe25bey57uZ5Ye65q2j56Gu6IyD5Zu0"
      },
      "unified_diff": "--- review/FAILED.md\n+++ final/FAILED.md\n@@ -1,6 +1,6 @@\n # R24　尝试与失败记录\n \n-三重组交替剥离给出了本轮冻结否定终点的作者证明。旧 R23 的端点收费下界没有用于扩大后的类。当前有一份稳定送审稿，正式非作者复核待进行。\n+三重组交替剥离给出了本轮冻结否定终点的作者证明。旧 R23 的端点收费下界没有用于扩大后的类。唯一一次独立非作者复核裁定 PASS_FULL_NEGATIVE。中文摘要有一项范围表述须修正（R24-C1），已按原报告逐字落实。主证明与公式在送审时已给出正确范围。\n \n EARLY_NEGATIVE.md 中从同一端扩展的相邻配对方案只产生一个前缀最小值，不能据此强制朝向逐步翻转。即使两端交替扩展，该方案仍缺覆盖粗容量的同一棵树。本轮改用三重组构造。EARLY_UPPER.md 的按切口秩比较给出一个以累计距离为条件的上界；风险近似本身不能保证该距离可求和。AUTHOR_UPPER.md 第 4 节保留其精确适用范围。\n \n"
    },
    {
      "path": "STATUS.json",
      "reason": "Administrative review closure",
      "before": {
        "bytes": 996,
        "sha256": "602af483e8a46d30398a1f37544eca3a3bfd26b13a7cc2074856247f3bd1c235",
        "base64": "ewogICJ0YXNrX2lkIjogIlAwOS1SMjQtSU5URVJJT1ItQklSVEgtQU5DSE9SLUNPU1QiLAogICJjbGFzc2lmaWNhdGlvbiI6ICJGVUxMX05FR0FUSVZFX1BST09GX1BFTkRJTkdfU09MRV9GT1JNQUxfUkVWSUVXIiwKICAiYm91bmRlZF9kZWxpdmVyeV9jb21wbGV0ZSI6IGZhbHNlLAogICJhdXRob3JfZW5kcG9pbnRfY2xhaW0iOiAibmVnYXRpdmUiLAogICJuZWdhdGl2ZV9lbmRwb2ludF9jbGFpbWVkIjogdHJ1ZSwKICAicG9zaXRpdmVfZW5kcG9pbnRfYWNoaWV2ZWQiOiBmYWxzZSwKICAiZXBzaWxvbl9yZWdpbWUiOiAiTWF5IGNob29zZSBlcHNpbG9uX3Qgc3RyaWN0bHkgZGVjcmVhc2luZyB0byB6ZXJvOyBubyBmaXhlZC1lcHNpbG9uIGVuZHBvaW50IGNsYWltZWQuIiwKICAiY2xhaW1lZF9ib3VuZCI6ICJGb3IgZWFjaCBpbnRlZ2VyIHQ+PTIgdGhlcmUgaXMgYSBzaW5nbGUgc3RyaWN0IGZpbml0ZSB1bmlmb3JtIGVudHJvcHkgc291cmNlIGFuZCBjb21tb24gZXBzaWxvbl90IHdpdGggYSBjb21wbGV0ZSB6ZXJvLW1vdmUgcHVyZS1TIHBhdGggYW5kIE0gPj0gdC9PbWVnYV90ID4gdC80IG9uIGV2ZXJ5IGNvbXBsZXRlIENfaW50IGNlcnRpZmljYXRlLCAzIDwgT21lZ2FfdCA8IDQuIiwKICAiZm9ybWFsX3Jldmlld19jb3VudCI6IDAsCiAgImZvcm1hbF9yZXZpZXdfbWF4IjogMSwKICAiZm9ybWFsX3ZlcmRpY3QiOiBudWxsLAogICJmb3JtYWxfcmVxdWlyZWRfY29ycmVjdGlvbnMiOiBudWxsLAogICJhdXRob3Jfc3RhZ2VfZmlsZV9yZXZpc2lvbnMiOiAwLAogICJzY2llbnRpZmljX2ZhaWx1cmVfaW5jcmVtZW50IjogMCwKICAic2NpZW50aWZpY19ydW5zIjogMCwKICAidHJhaW5pbmdfcnVucyI6IDAsCiAgIm5leHRfYWN0aW9uIjogIk9uZSBub25hdXRob3IgZm9ybWFsIHJldmlldyBvbiBhcmNoaXZlZCBzdGFibGUgYnl0ZXMsIHRoZW4gYm91bmRlZCBjb29yZGluYXRvciBoYW5kb2ZmLiBObyBzdWNjZXNzb3Igc2VsZi1kaXNwYXRjaC4iCn0K"
      },
      "after": {
        "bytes": 1125,
        "sha256": "5d69ead26c96d473fb529e460113866a206d53d5a09a6a06a027d83dcf24d04a",
        "base64": "ewogICJ0YXNrX2lkIjogIlAwOS1SMjQtSU5URVJJT1ItQklSVEgtQU5DSE9SLUNPU1QiLAogICJjbGFzc2lmaWNhdGlvbiI6ICJGVUxMX0ZST1pFTl9ORUdBVElWRV9DT01QTEVURUQiLAogICJib3VuZGVkX2RlbGl2ZXJ5X2NvbXBsZXRlIjogdHJ1ZSwKICAiYXV0aG9yX2VuZHBvaW50X2NsYWltIjogIm5lZ2F0aXZlIiwKICAibmVnYXRpdmVfZW5kcG9pbnRfY2xhaW1lZCI6IHRydWUsCiAgInBvc2l0aXZlX2VuZHBvaW50X2FjaGlldmVkIjogZmFsc2UsCiAgImVwc2lsb25fcmVnaW1lIjogIk1heSBjaG9vc2UgZXBzaWxvbl90IHN0cmljdGx5IGRlY3JlYXNpbmcgdG8gemVybzsgbm8gZml4ZWQtZXBzaWxvbiBlbmRwb2ludCBjbGFpbWVkLiIsCiAgImNsYWltZWRfYm91bmQiOiAiRm9yIGVhY2ggaW50ZWdlciB0Pj0yIHRoZXJlIGlzIGEgc2luZ2xlIHN0cmljdCBmaW5pdGUgdW5pZm9ybSBlbnRyb3B5IHNvdXJjZSBhbmQgY29tbW9uIGVwc2lsb25fdCB3aXRoIGEgY29tcGxldGUgemVyby1tb3ZlIHB1cmUtUyBwYXRoIGFuZCBNID49IHQvT21lZ2FfdCA+IHQvNCBvbiBldmVyeSBjb21wbGV0ZSBDX2ludCBjZXJ0aWZpY2F0ZSwgMyA8IE9tZWdhX3QgPCA0LiIsCiAgImZvcm1hbF9yZXZpZXdfY291bnQiOiAxLAogICJmb3JtYWxfcmV2aWV3X21heCI6IDEsCiAgImZvcm1hbF92ZXJkaWN0IjogIlBBU1NfRlVMTF9ORUdBVElWRSIsCiAgImZvcm1hbF9yZXF1aXJlZF9jb3JyZWN0aW9ucyI6IDEsCiAgImF1dGhvcl9zdGFnZV9maWxlX3JldmlzaW9ucyI6IDAsCiAgInNjaWVudGlmaWNfZmFpbHVyZV9pbmNyZW1lbnQiOiAwLAogICJzY2llbnRpZmljX3J1bnMiOiAwLAogICJ0cmFpbmluZ19ydW5zIjogMCwKICAibmV4dF9hY3Rpb24iOiAiUmV0dXJuIHRoaXMgYm91bmRlZCBSMjQgZGVsaXZlcnkgZm9yIGNvb3JkaW5hdG9yIGFjY2VwdGFuY2U7IG5vIHN1Y2Nlc3NvciBzZWxmLWRpc3BhdGNoLiIsCiAgIm5lZ2F0aXZlX2VuZHBvaW50X2FjaGlldmVkIjogdHJ1ZSwKICAiZm9ybWFsX2NvcnJlY3Rpb25zX3Jlc29sdmVkIjogMSwKICAiZm9ybWFsX2NvcnJlY3Rpb25zX291dHN0YW5kaW5nIjogMCwKICAiZm9ybWFsX2NvcnJlY3Rpb25faWRzIjogWwogICAgIlIyNC1DMSIKICBdCn0K"
      },
      "splice": {
        "offset_bytes": 79,
        "removed_base64": "TkVHQVRJVkVfUFJPT0ZfUEVORElOR19TT0xFX0ZPUk1BTF9SRVZJRVciLAogICJib3VuZGVkX2RlbGl2ZXJ5X2NvbXBsZXRlIjogZmFsc2UsCiAgImF1dGhvcl9lbmRwb2ludF9jbGFpbSI6ICJuZWdhdGl2ZSIsCiAgIm5lZ2F0aXZlX2VuZHBvaW50X2NsYWltZWQiOiB0cnVlLAogICJwb3NpdGl2ZV9lbmRwb2ludF9hY2hpZXZlZCI6IGZhbHNlLAogICJlcHNpbG9uX3JlZ2ltZSI6ICJNYXkgY2hvb3NlIGVwc2lsb25fdCBzdHJpY3RseSBkZWNyZWFzaW5nIHRvIHplcm87IG5vIGZpeGVkLWVwc2lsb24gZW5kcG9pbnQgY2xhaW1lZC4iLAogICJjbGFpbWVkX2JvdW5kIjogIkZvciBlYWNoIGludGVnZXIgdD49MiB0aGVyZSBpcyBhIHNpbmdsZSBzdHJpY3QgZmluaXRlIHVuaWZvcm0gZW50cm9weSBzb3VyY2UgYW5kIGNvbW1vbiBlcHNpbG9uX3Qgd2l0aCBhIGNvbXBsZXRlIHplcm8tbW92ZSBwdXJlLVMgcGF0aCBhbmQgTSA+PSB0L09tZWdhX3QgPiB0LzQgb24gZXZlcnkgY29tcGxldGUgQ19pbnQgY2VydGlmaWNhdGUsIDMgPCBPbWVnYV90IDwgNC4iLAogICJmb3JtYWxfcmV2aWV3X2NvdW50IjogMCwKICAiZm9ybWFsX3Jldmlld19tYXgiOiAxLAogICJmb3JtYWxfdmVyZGljdCI6IG51bGwsCiAgImZvcm1hbF9yZXF1aXJlZF9jb3JyZWN0aW9ucyI6IG51bGwsCiAgImF1dGhvcl9zdGFnZV9maWxlX3JldmlzaW9ucyI6IDAsCiAgInNjaWVudGlmaWNfZmFpbHVyZV9pbmNyZW1lbnQiOiAwLAogICJzY2llbnRpZmljX3J1bnMiOiAwLAogICJ0cmFpbmluZ19ydW5zIjogMCwKICAibmV4dF9hY3Rpb24iOiAiT25lIG5vbmF1dGhvciBmb3JtYWwgcmV2aWV3IG9uIGFyY2hpdmVkIHN0YWJsZSBieXRlcywgdGhlbiBib3VuZGVkIGNvb3JkaW5hdG9yIGhhbmRvZmYuIE5vIHN1Y2Nlc3NvciBzZWxmLWRpc3BhdGNoLiI=",
        "inserted_base64": "RlJPWkVOX05FR0FUSVZFX0NPTVBMRVRFRCIsCiAgImJvdW5kZWRfZGVsaXZlcnlfY29tcGxldGUiOiB0cnVlLAogICJhdXRob3JfZW5kcG9pbnRfY2xhaW0iOiAibmVnYXRpdmUiLAogICJuZWdhdGl2ZV9lbmRwb2ludF9jbGFpbWVkIjogdHJ1ZSwKICAicG9zaXRpdmVfZW5kcG9pbnRfYWNoaWV2ZWQiOiBmYWxzZSwKICAiZXBzaWxvbl9yZWdpbWUiOiAiTWF5IGNob29zZSBlcHNpbG9uX3Qgc3RyaWN0bHkgZGVjcmVhc2luZyB0byB6ZXJvOyBubyBmaXhlZC1lcHNpbG9uIGVuZHBvaW50IGNsYWltZWQuIiwKICAiY2xhaW1lZF9ib3VuZCI6ICJGb3IgZWFjaCBpbnRlZ2VyIHQ+PTIgdGhlcmUgaXMgYSBzaW5nbGUgc3RyaWN0IGZpbml0ZSB1bmlmb3JtIGVudHJvcHkgc291cmNlIGFuZCBjb21tb24gZXBzaWxvbl90IHdpdGggYSBjb21wbGV0ZSB6ZXJvLW1vdmUgcHVyZS1TIHBhdGggYW5kIE0gPj0gdC9PbWVnYV90ID4gdC80IG9uIGV2ZXJ5IGNvbXBsZXRlIENfaW50IGNlcnRpZmljYXRlLCAzIDwgT21lZ2FfdCA8IDQuIiwKICAiZm9ybWFsX3Jldmlld19jb3VudCI6IDEsCiAgImZvcm1hbF9yZXZpZXdfbWF4IjogMSwKICAiZm9ybWFsX3ZlcmRpY3QiOiAiUEFTU19GVUxMX05FR0FUSVZFIiwKICAiZm9ybWFsX3JlcXVpcmVkX2NvcnJlY3Rpb25zIjogMSwKICAiYXV0aG9yX3N0YWdlX2ZpbGVfcmV2aXNpb25zIjogMCwKICAic2NpZW50aWZpY19mYWlsdXJlX2luY3JlbWVudCI6IDAsCiAgInNjaWVudGlmaWNfcnVucyI6IDAsCiAgInRyYWluaW5nX3J1bnMiOiAwLAogICJuZXh0X2FjdGlvbiI6ICJSZXR1cm4gdGhpcyBib3VuZGVkIFIyNCBkZWxpdmVyeSBmb3IgY29vcmRpbmF0b3IgYWNjZXB0YW5jZTsgbm8gc3VjY2Vzc29yIHNlbGYtZGlzcGF0Y2guIiwKICAibmVnYXRpdmVfZW5kcG9pbnRfYWNoaWV2ZWQiOiB0cnVlLAogICJmb3JtYWxfY29ycmVjdGlvbnNfcmVzb2x2ZWQiOiAxLAogICJmb3JtYWxfY29ycmVjdGlvbnNfb3V0c3RhbmRpbmciOiAwLAogICJmb3JtYWxfY29ycmVjdGlvbl9pZHMiOiBbCiAgICAiUjI0LUMxIgogIF0="
      },
      "unified_diff": "--- review/STATUS.json\n+++ final/STATUS.json\n@@ -1,19 +1,25 @@\n {\n   \"task_id\": \"P09-R24-INTERIOR-BIRTH-ANCHOR-COST\",\n-  \"classification\": \"FULL_NEGATIVE_PROOF_PENDING_SOLE_FORMAL_REVIEW\",\n-  \"bounded_delivery_complete\": false,\n+  \"classification\": \"FULL_FROZEN_NEGATIVE_COMPLETED\",\n+  \"bounded_delivery_complete\": true,\n   \"author_endpoint_claim\": \"negative\",\n   \"negative_endpoint_claimed\": true,\n   \"positive_endpoint_achieved\": false,\n   \"epsilon_regime\": \"May choose epsilon_t strictly decreasing to zero; no fixed-epsilon endpoint claimed.\",\n   \"claimed_bound\": \"For each integer t>=2 there is a single strict finite uniform entropy source and common epsilon_t with a complete zero-move pure-S path and M >= t/Omega_t > t/4 on every complete C_int certificate, 3 < Omega_t < 4.\",\n-  \"formal_review_count\": 0,\n+  \"formal_review_count\": 1,\n   \"formal_review_max\": 1,\n-  \"formal_verdict\": null,\n-  \"formal_required_corrections\": null,\n+  \"formal_verdict\": \"PASS_FULL_NEGATIVE\",\n+  \"formal_required_corrections\": 1,\n   \"author_stage_file_revisions\": 0,\n   \"scientific_failure_increment\": 0,\n   \"scientific_runs\": 0,\n   \"training_runs\": 0,\n-  \"next_action\": \"One nonauthor formal review on archived stable bytes, then bounded coordinator handoff. No successor self-dispatch.\"\n+  \"next_action\": \"Return this bounded R24 delivery for coordinator acceptance; no successor self-dispatch.\",\n+  \"negative_endpoint_achieved\": true,\n+  \"formal_corrections_resolved\": 1,\n+  \"formal_corrections_outstanding\": 0,\n+  \"formal_correction_ids\": [\n+    \"R24-C1\"\n+  ]\n }\n"
    },
    {
      "path": "RESOURCE_LEDGER.json",
      "reason": "Administrative review closure",
      "before": {
        "bytes": 1758,
        "sha256": "ec10fd6b737802b0612604494529fcb17e77df4fc110fd36485ce22168819953",
        "base64": "ewogICJ0YXNrX2lkIjogIlAwOS1SMjQtSU5URVJJT1ItQklSVEgtQU5DSE9SLUNPU1QiLAogICJtb2RlIjogInB1cmVfYW5hbHl0aWMiLAogICJhdXRob3Jfcm9sZXMiOiBbCiAgICAicm9vdDogam9pbnQgY29uc3RydWN0aW9uLCBmdWxsIHJpc2sgYW5kIHByb3RvY29sIHByb29mIiwKICAgICJyMjRfYWx0ZXJuYXRpbmc6IGZpbml0ZSBzYXRlbGxpdGUgcmFua2luZyBhbmQgYWx0ZXJuYXRpbmcgY29yZSBwcmVmZXJlbmNlcyIsCiAgICAicjI0X25lZ2F0aXZlOiBzdHJpY3QgdW5pZm9ybSBlbnRyb3B5IHRyYW5zZmVyIGFuZCB1bnJlc3RyaWN0ZWQgYmVuY2htYXJrIiwKICAgICJyMjRfcG9zaXRpdmU6IGZ1bGwgY2hvcmRzLCBjb21wbGV0ZSBjb21wYXJhdG9yLCBhY3R1YWwgY2hhcmdlcyBhbmQgY29uZGl0aW9uYWwgdXBwZXIgY29tcGFyaXNvbiIKICBdLAogICJmb3JtYWxfaW5kZXBlbmRlbnRfcmV2aWV3cyI6IDAsCiAgImZvcm1hbF9yZXZpZXdfbGltaXQiOiAxLAogICJmb3JtYWxfcmVxdWlyZWRfY29ycmVjdGlvbnMiOiBudWxsLAogICJhdXRob3Jfc3RhZ2VfcmV2aXNpb25zIjogMCwKICAic2NpZW50aWZpY19pbnN0YW5jZV9ldmFsdWF0aW9ucyI6IDAsCiAgImNhbmRpZGF0ZV9udW1lcmljYWxfZXZhbHVhdGlvbnMiOiAwLAogICJleGVjdXRlZF9lbnVtZXJhdGlvbnMiOiAwLAogICJwYXJhbWV0ZXJfc2NhbnMiOiAwLAogICJzYW1wbGluZyI6IDAsCiAgInNpbXVsYXRpb25zIjogMCwKICAidHJhaW5pbmdfcnVucyI6IDAsCiAgImV4dGVybmFsX3NlYXJjaGVzIjogMCwKICAiaW5zdGFsbGF0aW9ucyI6IDAsCiAgInBheW1lbnRzIjogMCwKICAidXBsb2FkcyI6IDAsCiAgInNjaWVudGlmaWNfZmFpbHVyZXMiOiAwLAogICJvcGVyYXRpb25hbF9mYWlsdXJlcyI6IDAsCiAgImN1bXVsYXRpdmVfYnVkZ2V0IjogIk5vIHNjaWVudGlmaWMgb3IgbnVtZXJpY2FsIGV4cGVuZGl0dXJlLiBJbmhlcml0ZWQgYnVkZ2V0IG5vdCByZXNldC4iLAogICJzZXBhcmF0ZV9jb3N0cyI6IFsKICAgICJmdWxsIG9yaWdpbmFsIHNvdXJjZSBhY2Nlc3MsIHJlY29nbml0aW9uIG9mIHB1cmUtUyBmZWFzaWJpbGl0eSIsCiAgICAiY29vcmRpbmF0ZSBzZWxlY3Rpb24sIGFjY3VyYWN5LCBleGFjdCBtYXNrcyBhbmQgZmluaXRlIHN0cmljdCBnYXBzIiwKICAgICJjYW5kaWRhdGUgY29tcHV0YXRpb24sIGNvbXBhcmlzb24gYW5kIHJlamVjdGlvbiIsCiAgICAicm91dGUgcGxhbm5pbmcgYW5kIHdyaXRlcywgbW9kZWwgcmVmaXR0aW5nLCBzdGFnZSBhbmQgYnVmZmVyIHJlcG9ydHMiLAogICAgInJlc2lkZW50IG9iamVjdHMsIHRva2VuIGlkZW50aXR5IHRyYWNraW5nLCBzdG9yYWdlIGFuZCBsb2dzIgogIF0sCiAgImludGVncml0eSI6ICJGb3VyIGVhcmx5IG5vdGVzIGFuZCBmb3VyIGZpcnN0LXdyaXR0ZW4gbWFudXNjcmlwdHMgYXJjaGl2ZWQgaW4gZnVsbC4gU3RhYmxlIHJldmlldyBwYWNrYWdlIGNhcHR1cmVkIGJlZm9yZSB0aGUgc29sZSBpbmRlcGVuZGVudCByZXZpZXdlciBpcyBhc2tlZC4iLAogICJzY29wZSI6ICJQaHlzaWNhbCByZWNvdXJzZSBvZiBDX2ludCBvbiB0aGUgb3JpZ2luYWwgbXVfRj0wIGRvbWFpbi4gRml4ZWQgZXBzaWxvbiwgYnJvYWRlciByYXRlcywgZmluYWwgbmV0d29yayBzaXplIG9yIHF1YWxpdHksIGNvbXB1dGF0aW9uYWwgZGlzY292ZXJ5LCBvdmVyYWxsIG1hdGhlbWF0aWNhbCBmaW5hbCByZXZpZXcgYW5kIGV4dGVybmFsIG9yaWdpbmFsaXR5IHJlbWFpbiBzZXBhcmF0ZS4iCn0K"
      },
      "after": {
        "bytes": 1993,
        "sha256": "c7a01e3ee7fed3e5e8b94c520a0daf841dcbf5157473e2d50cdc022c61239963",
        "base64": "ewogICJ0YXNrX2lkIjogIlAwOS1SMjQtSU5URVJJT1ItQklSVEgtQU5DSE9SLUNPU1QiLAogICJtb2RlIjogInB1cmVfYW5hbHl0aWMiLAogICJhdXRob3Jfcm9sZXMiOiBbCiAgICAicm9vdDogam9pbnQgY29uc3RydWN0aW9uLCBmdWxsIHJpc2sgYW5kIHByb3RvY29sIHByb29mIiwKICAgICJyMjRfYWx0ZXJuYXRpbmc6IGZpbml0ZSBzYXRlbGxpdGUgcmFua2luZyBhbmQgYWx0ZXJuYXRpbmcgY29yZSBwcmVmZXJlbmNlcyIsCiAgICAicjI0X25lZ2F0aXZlOiBzdHJpY3QgdW5pZm9ybSBlbnRyb3B5IHRyYW5zZmVyIGFuZCB1bnJlc3RyaWN0ZWQgYmVuY2htYXJrIiwKICAgICJyMjRfcG9zaXRpdmU6IGZ1bGwgY2hvcmRzLCBjb21wbGV0ZSBjb21wYXJhdG9yLCBhY3R1YWwgY2hhcmdlcyBhbmQgY29uZGl0aW9uYWwgdXBwZXIgY29tcGFyaXNvbiIKICBdLAogICJmb3JtYWxfaW5kZXBlbmRlbnRfcmV2aWV3cyI6IDEsCiAgImZvcm1hbF9yZXZpZXdfbGltaXQiOiAxLAogICJmb3JtYWxfcmVxdWlyZWRfY29ycmVjdGlvbnMiOiAxLAogICJhdXRob3Jfc3RhZ2VfcmV2aXNpb25zIjogMCwKICAic2NpZW50aWZpY19pbnN0YW5jZV9ldmFsdWF0aW9ucyI6IDAsCiAgImNhbmRpZGF0ZV9udW1lcmljYWxfZXZhbHVhdGlvbnMiOiAwLAogICJleGVjdXRlZF9lbnVtZXJhdGlvbnMiOiAwLAogICJwYXJhbWV0ZXJfc2NhbnMiOiAwLAogICJzYW1wbGluZyI6IDAsCiAgInNpbXVsYXRpb25zIjogMCwKICAidHJhaW5pbmdfcnVucyI6IDAsCiAgImV4dGVybmFsX3NlYXJjaGVzIjogMCwKICAiaW5zdGFsbGF0aW9ucyI6IDAsCiAgInBheW1lbnRzIjogMCwKICAidXBsb2FkcyI6IDAsCiAgInNjaWVudGlmaWNfZmFpbHVyZXMiOiAwLAogICJvcGVyYXRpb25hbF9mYWlsdXJlcyI6IDAsCiAgImN1bXVsYXRpdmVfYnVkZ2V0IjogIk5vIHNjaWVudGlmaWMgb3IgbnVtZXJpY2FsIGV4cGVuZGl0dXJlLiBJbmhlcml0ZWQgYnVkZ2V0IG5vdCByZXNldC4iLAogICJzZXBhcmF0ZV9jb3N0cyI6IFsKICAgICJmdWxsIG9yaWdpbmFsIHNvdXJjZSBhY2Nlc3MsIHJlY29nbml0aW9uIG9mIHB1cmUtUyBmZWFzaWJpbGl0eSIsCiAgICAiY29vcmRpbmF0ZSBzZWxlY3Rpb24sIGFjY3VyYWN5LCBleGFjdCBtYXNrcyBhbmQgZmluaXRlIHN0cmljdCBnYXBzIiwKICAgICJjYW5kaWRhdGUgY29tcHV0YXRpb24sIGNvbXBhcmlzb24gYW5kIHJlamVjdGlvbiIsCiAgICAicm91dGUgcGxhbm5pbmcgYW5kIHdyaXRlcywgbW9kZWwgcmVmaXR0aW5nLCBzdGFnZSBhbmQgYnVmZmVyIHJlcG9ydHMiLAogICAgInJlc2lkZW50IG9iamVjdHMsIHRva2VuIGlkZW50aXR5IHRyYWNraW5nLCBzdG9yYWdlIGFuZCBsb2dzIgogIF0sCiAgImludGVncml0eSI6ICJGb3VyIGVhcmx5IG5vdGVzIGFuZCBmb3VyIGZpcnN0LXdyaXR0ZW4gbWFudXNjcmlwdHMgYXJjaGl2ZWQgaW4gZnVsbC4gU3RhYmxlIHJldmlldyBwYWNrYWdlIGNhcHR1cmVkIGJlZm9yZSB0aGUgc29sZSBpbmRlcGVuZGVudCByZXZpZXdlciBpcyBhc2tlZC4iLAogICJzY29wZSI6ICJQaHlzaWNhbCByZWNvdXJzZSBvZiBDX2ludCBvbiB0aGUgb3JpZ2luYWwgbXVfRj0wIGRvbWFpbi4gRml4ZWQgZXBzaWxvbiwgYnJvYWRlciByYXRlcywgZmluYWwgbmV0d29yayBzaXplIG9yIHF1YWxpdHksIGNvbXB1dGF0aW9uYWwgZGlzY292ZXJ5LCBvdmVyYWxsIG1hdGhlbWF0aWNhbCBmaW5hbCByZXZpZXcgYW5kIGV4dGVybmFsIG9yaWdpbmFsaXR5IHJlbWFpbiBzZXBhcmF0ZS4iLAogICJmb3JtYWxfdmVyZGljdCI6ICJQQVNTX0ZVTExfTkVHQVRJVkUiLAogICJmb3JtYWxfY29ycmVjdGlvbnNfcmVzb2x2ZWQiOiAxLAogICJmb3JtYWxfY29ycmVjdGlvbnNfb3V0c3RhbmRpbmciOiAwLAogICJmb3JtYWxfY29ycmVjdGlvbl9jYXRlZ29yeSI6ICJSMjQtQzEsIG1pbm9yIHNjb3BlIHdvcmRpbmcgaW4gdGhlIENoaW5lc2Ugc3VtbWFyeSIsCiAgIm9wdGlvbmFsX2NoYW5nZXNfcmVxdWVzdGVkIjogMAp9Cg=="
      },
      "splice": {
        "offset_bytes": 463,
        "removed_base64": "MCwKICAiZm9ybWFsX3Jldmlld19saW1pdCI6IDEsCiAgImZvcm1hbF9yZXF1aXJlZF9jb3JyZWN0aW9ucyI6IG51bGwsCiAgImF1dGhvcl9zdGFnZV9yZXZpc2lvbnMiOiAwLAogICJzY2llbnRpZmljX2luc3RhbmNlX2V2YWx1YXRpb25zIjogMCwKICAiY2FuZGlkYXRlX251bWVyaWNhbF9ldmFsdWF0aW9ucyI6IDAsCiAgImV4ZWN1dGVkX2VudW1lcmF0aW9ucyI6IDAsCiAgInBhcmFtZXRlcl9zY2FucyI6IDAsCiAgInNhbXBsaW5nIjogMCwKICAic2ltdWxhdGlvbnMiOiAwLAogICJ0cmFpbmluZ19ydW5zIjogMCwKICAiZXh0ZXJuYWxfc2VhcmNoZXMiOiAwLAogICJpbnN0YWxsYXRpb25zIjogMCwKICAicGF5bWVudHMiOiAwLAogICJ1cGxvYWRzIjogMCwKICAic2NpZW50aWZpY19mYWlsdXJlcyI6IDAsCiAgIm9wZXJhdGlvbmFsX2ZhaWx1cmVzIjogMCwKICAiY3VtdWxhdGl2ZV9idWRnZXQiOiAiTm8gc2NpZW50aWZpYyBvciBudW1lcmljYWwgZXhwZW5kaXR1cmUuIEluaGVyaXRlZCBidWRnZXQgbm90IHJlc2V0LiIsCiAgInNlcGFyYXRlX2Nvc3RzIjogWwogICAgImZ1bGwgb3JpZ2luYWwgc291cmNlIGFjY2VzcywgcmVjb2duaXRpb24gb2YgcHVyZS1TIGZlYXNpYmlsaXR5IiwKICAgICJjb29yZGluYXRlIHNlbGVjdGlvbiwgYWNjdXJhY3ksIGV4YWN0IG1hc2tzIGFuZCBmaW5pdGUgc3RyaWN0IGdhcHMiLAogICAgImNhbmRpZGF0ZSBjb21wdXRhdGlvbiwgY29tcGFyaXNvbiBhbmQgcmVqZWN0aW9uIiwKICAgICJyb3V0ZSBwbGFubmluZyBhbmQgd3JpdGVzLCBtb2RlbCByZWZpdHRpbmcsIHN0YWdlIGFuZCBidWZmZXIgcmVwb3J0cyIsCiAgICAicmVzaWRlbnQgb2JqZWN0cywgdG9rZW4gaWRlbnRpdHkgdHJhY2tpbmcsIHN0b3JhZ2UgYW5kIGxvZ3MiCiAgXSwKICAiaW50ZWdyaXR5IjogIkZvdXIgZWFybHkgbm90ZXMgYW5kIGZvdXIgZmlyc3Qtd3JpdHRlbiBtYW51c2NyaXB0cyBhcmNoaXZlZCBpbiBmdWxsLiBTdGFibGUgcmV2aWV3IHBhY2thZ2UgY2FwdHVyZWQgYmVmb3JlIHRoZSBzb2xlIGluZGVwZW5kZW50IHJldmlld2VyIGlzIGFza2VkLiIsCiAgInNjb3BlIjogIlBoeXNpY2FsIHJlY291cnNlIG9mIENfaW50IG9uIHRoZSBvcmlnaW5hbCBtdV9GPTAgZG9tYWluLiBGaXhlZCBlcHNpbG9uLCBicm9hZGVyIHJhdGVzLCBmaW5hbCBuZXR3b3JrIHNpemUgb3IgcXVhbGl0eSwgY29tcHV0YXRpb25hbCBkaXNjb3ZlcnksIG92ZXJhbGwgbWF0aGVtYXRpY2FsIGZpbmFsIHJldmlldyBhbmQgZXh0ZXJuYWwgb3JpZ2luYWxpdHkgcmVtYWluIHNlcGFyYXRlLiI=",
        "inserted_base64": "MSwKICAiZm9ybWFsX3Jldmlld19saW1pdCI6IDEsCiAgImZvcm1hbF9yZXF1aXJlZF9jb3JyZWN0aW9ucyI6IDEsCiAgImF1dGhvcl9zdGFnZV9yZXZpc2lvbnMiOiAwLAogICJzY2llbnRpZmljX2luc3RhbmNlX2V2YWx1YXRpb25zIjogMCwKICAiY2FuZGlkYXRlX251bWVyaWNhbF9ldmFsdWF0aW9ucyI6IDAsCiAgImV4ZWN1dGVkX2VudW1lcmF0aW9ucyI6IDAsCiAgInBhcmFtZXRlcl9zY2FucyI6IDAsCiAgInNhbXBsaW5nIjogMCwKICAic2ltdWxhdGlvbnMiOiAwLAogICJ0cmFpbmluZ19ydW5zIjogMCwKICAiZXh0ZXJuYWxfc2VhcmNoZXMiOiAwLAogICJpbnN0YWxsYXRpb25zIjogMCwKICAicGF5bWVudHMiOiAwLAogICJ1cGxvYWRzIjogMCwKICAic2NpZW50aWZpY19mYWlsdXJlcyI6IDAsCiAgIm9wZXJhdGlvbmFsX2ZhaWx1cmVzIjogMCwKICAiY3VtdWxhdGl2ZV9idWRnZXQiOiAiTm8gc2NpZW50aWZpYyBvciBudW1lcmljYWwgZXhwZW5kaXR1cmUuIEluaGVyaXRlZCBidWRnZXQgbm90IHJlc2V0LiIsCiAgInNlcGFyYXRlX2Nvc3RzIjogWwogICAgImZ1bGwgb3JpZ2luYWwgc291cmNlIGFjY2VzcywgcmVjb2duaXRpb24gb2YgcHVyZS1TIGZlYXNpYmlsaXR5IiwKICAgICJjb29yZGluYXRlIHNlbGVjdGlvbiwgYWNjdXJhY3ksIGV4YWN0IG1hc2tzIGFuZCBmaW5pdGUgc3RyaWN0IGdhcHMiLAogICAgImNhbmRpZGF0ZSBjb21wdXRhdGlvbiwgY29tcGFyaXNvbiBhbmQgcmVqZWN0aW9uIiwKICAgICJyb3V0ZSBwbGFubmluZyBhbmQgd3JpdGVzLCBtb2RlbCByZWZpdHRpbmcsIHN0YWdlIGFuZCBidWZmZXIgcmVwb3J0cyIsCiAgICAicmVzaWRlbnQgb2JqZWN0cywgdG9rZW4gaWRlbnRpdHkgdHJhY2tpbmcsIHN0b3JhZ2UgYW5kIGxvZ3MiCiAgXSwKICAiaW50ZWdyaXR5IjogIkZvdXIgZWFybHkgbm90ZXMgYW5kIGZvdXIgZmlyc3Qtd3JpdHRlbiBtYW51c2NyaXB0cyBhcmNoaXZlZCBpbiBmdWxsLiBTdGFibGUgcmV2aWV3IHBhY2thZ2UgY2FwdHVyZWQgYmVmb3JlIHRoZSBzb2xlIGluZGVwZW5kZW50IHJldmlld2VyIGlzIGFza2VkLiIsCiAgInNjb3BlIjogIlBoeXNpY2FsIHJlY291cnNlIG9mIENfaW50IG9uIHRoZSBvcmlnaW5hbCBtdV9GPTAgZG9tYWluLiBGaXhlZCBlcHNpbG9uLCBicm9hZGVyIHJhdGVzLCBmaW5hbCBuZXR3b3JrIHNpemUgb3IgcXVhbGl0eSwgY29tcHV0YXRpb25hbCBkaXNjb3ZlcnksIG92ZXJhbGwgbWF0aGVtYXRpY2FsIGZpbmFsIHJldmlldyBhbmQgZXh0ZXJuYWwgb3JpZ2luYWxpdHkgcmVtYWluIHNlcGFyYXRlLiIsCiAgImZvcm1hbF92ZXJkaWN0IjogIlBBU1NfRlVMTF9ORUdBVElWRSIsCiAgImZvcm1hbF9jb3JyZWN0aW9uc19yZXNvbHZlZCI6IDEsCiAgImZvcm1hbF9jb3JyZWN0aW9uc19vdXRzdGFuZGluZyI6IDAsCiAgImZvcm1hbF9jb3JyZWN0aW9uX2NhdGVnb3J5IjogIlIyNC1DMSwgbWlub3Igc2NvcGUgd29yZGluZyBpbiB0aGUgQ2hpbmVzZSBzdW1tYXJ5IiwKICAib3B0aW9uYWxfY2hhbmdlc19yZXF1ZXN0ZWQiOiAw"
      },
      "unified_diff": "--- review/RESOURCE_LEDGER.json\n+++ final/RESOURCE_LEDGER.json\n@@ -7,9 +7,9 @@\n     \"r24_negative: strict uniform entropy transfer and unrestricted benchmark\",\n     \"r24_positive: full chords, complete comparator, actual charges and conditional upper comparison\"\n   ],\n-  \"formal_independent_reviews\": 0,\n+  \"formal_independent_reviews\": 1,\n   \"formal_review_limit\": 1,\n-  \"formal_required_corrections\": null,\n+  \"formal_required_corrections\": 1,\n   \"author_stage_revisions\": 0,\n   \"scientific_instance_evaluations\": 0,\n   \"candidate_numerical_evaluations\": 0,\n@@ -33,5 +33,10 @@\n     \"resident objects, token identity tracking, storage and logs\"\n   ],\n   \"integrity\": \"Four early notes and four first-written manuscripts archived in full. Stable review package captured before the sole independent reviewer is asked.\",\n-  \"scope\": \"Physical recourse of C_int on the original mu_F=0 domain. Fixed epsilon, broader rates, final network size or quality, computational discovery, overall mathematical final review and external originality remain separate.\"\n+  \"scope\": \"Physical recourse of C_int on the original mu_F=0 domain. Fixed epsilon, broader rates, final network size or quality, computational discovery, overall mathematical final review and external originality remain separate.\",\n+  \"formal_verdict\": \"PASS_FULL_NEGATIVE\",\n+  \"formal_corrections_resolved\": 1,\n+  \"formal_corrections_outstanding\": 0,\n+  \"formal_correction_category\": \"R24-C1, minor scope wording in the Chinese summary\",\n+  \"optional_changes_requested\": 0\n }\n"
    }
  ],
  "unaffected_review_inputs": [
    {
      "path": "AUTHOR_FIRST_WRITE_BASELINES.json",
      "bytes": 57878,
      "sha256": "288f540a696d75cc3335b6a961faebb0061d45ce6c28583793c598165d99646d"
    },
    {
      "path": "AUTHOR_NEGATIVE.md",
      "bytes": 11643,
      "sha256": "059c4622daca88ea2833303d35676e48af50b565e2a404f93344b5dc6e34bde8"
    },
    {
      "path": "AUTHOR_SWING.md",
      "bytes": 6648,
      "sha256": "1890268e4e1f0513b8b0fef971141db71074deabdae7442a61dd62ee58370a87"
    },
    {
      "path": "AUTHOR_UPPER.md",
      "bytes": 10513,
      "sha256": "7b9b8f240c791c73afb48c6a3d9132cd14e278b80aa3d2f6bc9cb92cdeeb08d8"
    },
    {
      "path": "DEVELOPMENT_BASELINES.json",
      "bytes": 10715,
      "sha256": "099816aaeb05d1d0801d009017629b4b67ceab687ec2ab7380645e91e056ff41"
    },
    {
      "path": "DISPATCH.json",
      "bytes": 1176,
      "sha256": "df2a68f706d915152241d9192a8ea30f52203658094dc4224c2aab49ee99822a"
    },
    {
      "path": "DISPATCH_MESSAGE.md",
      "bytes": 963,
      "sha256": "23bc7791d315f616018beae6027a6e3201564b49ece4549cb793ec3724e1d17c"
    },
    {
      "path": "EARLY_NEGATIVE.md",
      "bytes": 1575,
      "sha256": "b799dbc8565031c8a36aa8af1a5f9d9cbce1819a36a4c66e49e56e46849ed949"
    },
    {
      "path": "EARLY_ROOT.md",
      "bytes": 2608,
      "sha256": "dc5add0cb8de4943e971af1540f60742a245b97fb1055e3e6c2a87e21b8e37ce"
    },
    {
      "path": "EARLY_SWING.md",
      "bytes": 1616,
      "sha256": "0368b8f4464d583eca803e520d121bbf9b626a63fea1b4f9773e77a6c72116fe"
    },
    {
      "path": "EARLY_UPPER.md",
      "bytes": 1520,
      "sha256": "c475155620ebb53597e47dc52d7b0c3d1115e2b6775896532d76b71a207ea019"
    },
    {
      "path": "OPERATION_PROTOCOL.md",
      "bytes": 2388,
      "sha256": "beb4fc8233e62ff341223c3db778985039abbd30c21c4b4bc3080c1324f9a6b7"
    },
    {
      "path": "QUALITY_ADDENDUM.md",
      "bytes": 1006,
      "sha256": "3c21d2a20c4ec9dfd02b56950cfa48c55ccdb2334a5ab45a469833870f2f1f2b"
    },
    {
      "path": "QUESTION.md",
      "bytes": 5035,
      "sha256": "53d6358421f405ebdf4e79c2ebdd82610476117849521e5b32e7583193bbffef"
    },
    {
      "path": "SOURCE_BINDINGS.json",
      "bytes": 10319,
      "sha256": "a583877bc061f17b5e6bae0939cde576266f1f81afecc0c6ce6d8dd2a960ee7f"
    },
    {
      "path": "THEORY.md",
      "bytes": 13884,
      "sha256": "b4ebfc0533c7e1b51951abbec1f9b0eb4c05dc98e7c54c28a9a6b4b61e00a3e4"
    }
  ]
}
```
