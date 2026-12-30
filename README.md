**Mayank Rajput** · I build React interfaces and the APIs behind them. B.Tech CSE (AI/ML) · Open to frontend and full-stack internships.

<!-- last-character:start -->

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/dash/narrow-dark-82f297e10767.svg">
  <source media="(max-width: 600px)" srcset="assets/dash/narrow-light-34ab7e96c831.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/dash/wide-dark-5c6a3ec0d08b.svg">
  <img width="100%" alt="The last character. Missing folder in pacegate #12. Compare A and B below." src="assets/dash/wide-light-806ad5d5fbba.svg">
</picture>

## Where does a missing folder point?

**A**　`--managed-dir`<br>
**B**　`--managed-dir "./my settings"`

<details>
<summary>Read the fix</summary>

A must stop before the command can fall back to a system folder. I made the parser require a folder whenever the flag is present. B shows the tested path in shell quotes.

</details>

<details>
<summary>What else did I check?</summary>

A blank argument or another flag also fails. Omitting the option entirely is allowed.

</details>

**From my work**　[pacegate #12](https://github.com/farisbasha/pacegate/pull/12) · [Test lines](https://github.com/farisbasha/pacegate/blob/18fbe685f07ad012560fd47ff69aa8d71697572e/test/unit/managed-dir.test.js#L5-L17) · [LifeLens intake](https://github.com/hub-mayank/LIfeLens/blob/HEAD/frontend/src/ContextIntake.jsx) · [evidlens](https://github.com/hub-mayank/pdf-rag-workbench) · [Portfolio](https://www.mayankrajput.dev/)

Another case　[webdeck #5](https://github.com/arthur-devv/webdeck/pull/5) · Singular and plural

<!-- last-character:end -->

[All eight cases](editions/ARCHIVE.md) · [Community Library](https://github.com/hub-mayank/library) · [LinkedIn](https://www.linkedin.com/in/mayankrajput-dev/) · [Contact me about an internship](https://www.mayankrajput.dev/#contact)
