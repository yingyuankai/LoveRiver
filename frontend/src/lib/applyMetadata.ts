type Metadata = Readonly<{ title: string; description: string }>

export function applyMetadata(meta: Metadata): void {
  document.title = meta.title
  document
    .querySelector<HTMLMetaElement>('meta[name="description"]')
    ?.setAttribute('content', meta.description)
}
