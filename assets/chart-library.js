const normalize = (value) => value.normalize('NFKC').toLowerCase().replace(/\s+/gu, '')
const separator = /\s+[-–—]\s+/gu

// A song can appear in several charts. Keep one rank per recording.
export function chartEntries(charts) {
  const unique = new Map()
  for (const { name, tracks } of charts) {
    if (!name || !Array.isArray(tracks)) continue
    for (const { id, title, artist, rank } of tracks) {
      if (!/^[1-9]\d*$/.test(id) || unique.has(id)) continue
      if (typeof title !== 'string' || !title.trim() || !Number.isInteger(rank) || rank < 1) continue
      unique.set(id, { id, title, artist: typeof artist === 'string' ? artist : '', rank, chart: name })
    }
  }
  return [...unique.values()]
}

// Work entirely in the tab. Keep the full title first, including any hyphens.
export function pairSongs(songs, tracks, firstLocal) {
  const titles = new Map()
  for (const song of songs) {
    const key = normalize(song.title)
    if (!titles.has(key)) titles.set(key, [])
    titles.get(key).push(song)
  }
  const bySong = new Map()
  const byTrack = new Map()
  for (let i = firstLocal; i < tracks.length; i++) {
    const name = tracks[i].title.normalize('NFKC').trim()
    const candidates = new Set(titles.get(normalize(name)))
    if (!candidates.size) {
      for (const split of name.matchAll(separator)) {
        const a = normalize(name.slice(0, split.index))
        const b = normalize(name.slice(split.index + split[0].length))
        for (const [title, singer] of [
          [b, a],
          [a, b],
        ]) {
          for (const song of titles.get(title) || []) {
            const artist = normalize(song.artist)
            if (artist && (artist === singer || artist.split('/').includes(singer))) candidates.add(song)
          }
        }
      }
    }
    // Never guess between different recordings with the same name.
    if (candidates.size !== 1) continue
    const [song] = candidates
    if (bySong.has(song.id)) continue
    bySong.set(song.id, i)
    byTrack.set(i, song)
  }
  return { bySong, byTrack }
}
