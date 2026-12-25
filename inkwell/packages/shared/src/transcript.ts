import { z } from 'zod';

export const MessageRoleSchema = z.enum(['user', 'assistant', 'system']);
export type MessageRole = z.infer<typeof MessageRoleSchema>;

export const SourceRefSchema = z.object({
  kind: z.enum(['document', 'conversation', 'revision']),
  path: z.string().optional(),
  id: z.string().optional(),
  title: z.string().optional(),
  headingPath: z.string().optional(),
  revision: z.string().optional(),
  tier: z.string().optional(),
  messageId: z.string().optional(),
  charRange: z.tuple([z.number(), z.number()]).optional(),
});
export type SourceRef = z.infer<typeof SourceRefSchema>;

export const InvestigationStepSchema = z.object({
  tool: z.string(),
  summary: z.string(),
});
export type InvestigationStep = z.infer<typeof InvestigationStepSchema>;

/** Machine metadata carried in the `<!-- inkwell:msg {...} -->` comment. */
export const MessageMetaSchema = z.object({
  id: z.string(),
  /** original message id when copied by a fork */
  copiedFrom: z.string().optional(),
  ts: z.string().datetime({ offset: true }),
  model: z.string().optional(),
  effort: z.string().optional(),
  responseId: z.string().optional(),
  usage: z.object({ input: z.number(), output: z.number(), reasoning: z.number().optional() }).optional(),
  attachments: z.array(z.string()).optional(),
  proposal: z.string().optional(),
  /** For system messages recording an outcome. */
  event: z.string().optional(),
  parent: z.string().optional(),
});
export type MessageMeta = z.infer<typeof MessageMetaSchema>;

export interface Message {
  role: MessageRole;
  meta: MessageMeta;
  /** Body text excluding the Sources/Investigation detail blocks. */
  text: string;
  sources?: SourceRef[];
  investigation?: InvestigationStep[];
}
