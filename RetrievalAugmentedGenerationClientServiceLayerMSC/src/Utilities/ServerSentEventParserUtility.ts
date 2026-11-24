export interface ServerSentEventFrameInterfaceModel {
  event: string;
  data: string;
}

// Generic fetch()+ReadableStream SSE-over-POST frame parser - the browser's
// native EventSource API only supports GET, so it cannot be used for the
// batch upload stream (or the existing, currently-unused AskQuestionStream
// endpoint either). Reusable by any future SSE-over-POST endpoint, not just
// this one (research.md §4 in specs/002-knowledge-base-manager/).
export default class ServerSentEventParserUtility {
  public static current: ServerSentEventParserUtility = new ServerSentEventParserUtility();

  public async *parseStream(
    response: Response
  ): AsyncGenerator<ServerSentEventFrameInterfaceModel> {
    if (!response.body) return;

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });

      let separatorIndex = buffer.indexOf('\n\n');
      while (separatorIndex !== -1) {
        const rawFrame = buffer.slice(0, separatorIndex);
        buffer = buffer.slice(separatorIndex + 2);

        const frame = this.parseFrame(rawFrame);
        if (frame) yield frame;

        separatorIndex = buffer.indexOf('\n\n');
      }
    }
  }

  private parseFrame(rawFrame: string): ServerSentEventFrameInterfaceModel | null {
    let eventName = 'message';
    const dataLines: string[] = [];

    for (const line of rawFrame.split('\n')) {
      if (line.startsWith('event:')) {
        eventName = line.slice('event:'.length).trim();
      } else if (line.startsWith('data:')) {
        dataLines.push(line.slice('data:'.length).trim());
      }
    }

    if (dataLines.length === 0) return null;
    return { event: eventName, data: dataLines.join('\n') };
  }
}
