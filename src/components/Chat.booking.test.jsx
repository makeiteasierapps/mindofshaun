import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';

import { AssistantText } from '@/components/Chat';
import { BOOKING_URL } from '@/content';
import { withBookingMarkdown } from '@/lib/bookingMarkdown';

describe('booking markdown safeguard', () => {
    it('turns a bare booking URL into a Book a call markdown link', () => {
        expect(withBookingMarkdown(`See ${BOOKING_URL} for times.`)).toBe(
            `See [Book a call](${BOOKING_URL}) for times.`,
        );
        expect(withBookingMarkdown(`[Book a call](${BOOKING_URL})`)).toBe(
            `[Book a call](${BOOKING_URL})`,
        );
    });

    it('renders a bare booking URL as a Book a call link', () => {
        render(
            <AssistantText
                text={`Open times are here: ${BOOKING_URL}`}
                live={false}
                reduce
            />,
        );

        const link = screen.getByRole('link', { name: /Book a call/ });
        expect(link.getAttribute('href')).toBe(BOOKING_URL);
        expect(screen.queryByText(BOOKING_URL)).toBeNull();
    });
});
