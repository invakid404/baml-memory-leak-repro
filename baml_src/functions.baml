function ExtractResume(resume: string) -> Resume {
  client CustomSonnet
  prompt #"
    {{ ctx.output_format }}

    {{ _.role("user") }}
    Extract from this content:
    {{ resume }}
  "#
}
