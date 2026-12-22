// Shared types for the Englisity Worker. Types only: nothing here ends up in the deployed code.

// The parts of Workers AI this site uses. Replies differ per model, so they are checked where they are read.
export interface AiBinding {
  run(model: string, input: Record<string, unknown>): Promise<unknown>;
}

// Bindings (wrangler.jsonc) and secrets (Cloudflare dashboard). Everything except ASSETS can be missing,
// so the code must check before using it.
export interface Env {
  ASSETS: { fetch(request: Request): Promise<Response> };
  STATS?: D1Database;
  AI?: AiBinding;
  TELEGRAM_BOT_TOKEN?: string;
  TELEGRAM_CHAT_ID?: string;
  TELEGRAM_API?: string; // only to point at another Telegram server
  STATS_PASSWORD?: string;
  ANTHROPIC_API_KEY?: string;
  CLAUDE_MODEL?: string; // only to try another Claude model
}

export type WaitUntil = Pick<ExecutionContext, "waitUntil">;

// JSON sent by a browser or an AI: any field can be missing or have the wrong type.
export type Loose = Record<string, unknown>;

export interface Prompt { system: string; user: string }

export type Bands = Record<string, number>;

export interface BandFeedback {
  bands: Bands;
  reasons: Record<string, string>;
  overall: number;
  summary: string;
  strengths: string[];
  improvements: { criterion: string; advice: string }[];
  corrections: { original: string; better: string; why: string }[];
}

export interface SpeakingPart { part: number; questions: string[]; seconds: number; text: string; words: number }

export interface WritingSample { level: string; essay: string; task?: 1 | 2; question?: string; data?: string }
export interface SpeakingSample { level: string; part: number; seconds: number; questions: string[]; text: string }
