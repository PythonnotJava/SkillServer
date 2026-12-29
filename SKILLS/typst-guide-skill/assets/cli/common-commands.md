# Typst CLI recipes

Run the following examples from the skill directory. For your own project, replace `assets` with the directory containing the entry file and all its dependencies.

## Check the installation

```sh
typst --version
typst help compile
typst fonts
typst fonts --variants
```

Add `--font-path ./fonts` if your project includes its own fonts. A font name must match an installed family or one in the supplied directory.

## Build and preview

```sh
typst compile --root assets assets/demos/01-hello.typ hello.pdf
typst compile --root assets assets/demos/04-page-setup.typ 'page-{p}.png' --ppi 144
typst compile --root assets assets/demos/05-math.typ 'math-{p}.svg'
typst compile --root assets --input "title=Field Report" --input draft=true assets/demos/13-cli-input.typ draft.pdf
typst watch --root assets assets/demos/11-template/main.typ template.pdf
```

Quote image filenames containing `{p}` so each page gets its own file. Watch mode stays active until interrupted. CLI input values arrive as strings, so compare a flag with `"true"` or convert numeric input before arithmetic.

## Inspect document structure

```sh
typst eval --root assets --in assets/demos/06-table.typ 'query(heading)'
typst eval --root assets --in assets/demos/06-table.typ 'query(<tab-basic>).map(it => it.caption)'
```

For older installations that lack the `eval --in` option, use `typst query --root assets assets/demos/06-table.typ heading`. A query returns structured data. Use it to check a selector or label, then inspect the rendered output for layout issues.

## Troubleshooting

- For a missing CSV or bibliography, check the project root and the source file's relative path.
- For a missing label, check spelling and whether the target element is created in the current build.
- For a nonzero exit code, read the first diagnostic and the source range it points to. Fix that issue and rebuild before investigating later errors.
- In automation, create the output directory before compiling and check the exit code before publishing any existing output.
