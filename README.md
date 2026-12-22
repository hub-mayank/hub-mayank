**Mayank Rajput** · I build React interfaces and the APIs behind them. B.Tech CSE (AI/ML) · Open to frontend and full-stack internships.

<!-- last-character:start -->

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/semi/narrow-dark-7fa3d737d3bc.svg">
  <source media="(max-width: 600px)" srcset="assets/semi/narrow-light-6645942c18bc.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/semi/wide-dark-37c0318e6ea0.svg">
  <img width="100%" alt="The last character. Comment boundary in 8f4e #1644. Compare A and B below." src="assets/semi/wide-light-449d5d177152.svg">
</picture>

## Should one space change the editor menu?

**A**　`#skipExecution ; comment`<br>
**B**　`#skipExecution; comment`

<details>
<summary>Read the fix</summary>

Both lines mean the module is already skipped. I used the tokenizer’s comment boundary so the editor offers Unskip even when the semicolon touches the directive.

</details>

<details>
<summary>What else did I check?</summary>

I checked both module and group menus. Unskip must remove the existing directive.

</details>

**From my work**　[8f4e #1644](https://github.com/8f4e/8f4e/pull/1644) · [Test lines](https://github.com/8f4e/8f4e/blob/544afa32d210e676425542cb6febe30686f2ebc0/compiler/packages/sub-program/packages/tokenizer/src/syntax/isSkipExecutionDirective.test.ts#L12-L15) · [LifeLens intake](https://github.com/hub-mayank/LIfeLens/blob/HEAD/frontend/src/ContextIntake.jsx) · [evidlens](https://github.com/hub-mayank/pdf-rag-workbench) · [Portfolio](https://www.mayankrajput.dev/)

Another case　[Voxam #82](https://github.com/hub-mayank/Voxam/pull/82) · Filler words

<!-- last-character:end -->

[All eight cases](editions/ARCHIVE.md) · [Community Library](https://github.com/hub-mayank/library) · [LinkedIn](https://www.linkedin.com/in/mayankrajput-dev/) · [Contact me about an internship](https://www.mayankrajput.dev/#contact)
