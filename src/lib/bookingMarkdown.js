import { BOOKING_URL } from '@/content';

const BARE_BOOKING_URL = new RegExp(
    `(?<!\\]\\()${BOOKING_URL.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}`,
    'g',
);

export function withBookingMarkdown(text) {
    if (typeof text !== 'string' || !text) {
        return text;
    }
    return text.replace(BARE_BOOKING_URL, `[Book a call](${BOOKING_URL})`);
}
