import re


class TextChunkerUtility:
    """
    Utility for chunking raw text into retrieval-sized passages with configurable overlap.

    Singleton per §8 CODING-RULES.md — use ``TextChunkerUtility.Current()``.
    """

    _current: "TextChunkerUtility | None" = None

    def __init__(self) -> None:
        if TextChunkerUtility._current is not None:
            raise RuntimeError(
                "TextChunkerUtility is a Singleton; use TextChunkerUtility.Current()."
            )

    @classmethod
    def Current(cls) -> "TextChunkerUtility":
        if cls._current is None:
            cls._current = cls()
        return cls._current

    def ChunkText(
        self,
        text: str,
        chunkSize: int = 800,
        chunkOverlap: int = 150,
    ) -> list[str]:
        """
        Split a document string into chunks of approximately ``chunkSize`` characters
        with ``chunkOverlap`` characters of overlap between consecutive chunks.
        """
        cleanText = text.strip()
        if not cleanText:
            return []

        if len(cleanText) <= chunkSize:
            return [cleanText]

        # Split on natural boundaries
        separators = ["\n\n", "\n", ". ", "? ", "! ", " ", ""]
        return self._RecursiveSplit(cleanText, separators, chunkSize, chunkOverlap)

    def _RecursiveSplit(
        self,
        text: str,
        separators: list[str],
        chunkSize: int,
        chunkOverlap: int,
    ) -> list[str]:
        if not separators:
            return [text[i : i + chunkSize] for i in range(0, len(text), chunkSize - chunkOverlap)]

        separator = separators[0]
        remainingSeparators = separators[1:]

        splits = text.split(separator) if separator else list(text)

        chunks: list[str] = []
        currentChunk = ""

        for part in splits:
            piece = (currentChunk + separator + part).strip() if currentChunk else part.strip()
            if len(piece) <= chunkSize:
                currentChunk = piece
            else:
                if currentChunk:
                    chunks.append(currentChunk)
                    # Compute overlap
                    overlapStart = max(0, len(currentChunk) - chunkOverlap)
                    overlapText = currentChunk[overlapStart:]
                    currentChunk = (overlapText + separator + part).strip()
                else:
                    subSplits = self._RecursiveSplit(
                        part, remainingSeparators, chunkSize, chunkOverlap
                    )
                    chunks.extend(subSplits)
                    currentChunk = ""

        if currentChunk and (not chunks or chunks[-1] != currentChunk):
            chunks.append(currentChunk)

        # Final filtering of empty or whitespace-only chunks
        return [c for c in (re.sub(r"\s+", " ", c).strip() for c in chunks) if c]
