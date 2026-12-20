import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';

import { ProjectCard } from '@/components/ProjectCard';
import { projects } from '@/content';

describe('ProjectCard', () => {
    it('does not take focus, because the card itself is not actionable', () => {
        const project = projects.find((item) => item.id === 'ai-workflow-studio');
        render(<ProjectCard project={project} />);

        const card = document.getElementById('ai-workflow-studio');
        card.focus();

        expect(card.getAttribute('tabindex')).toBeNull();
        expect(document.activeElement).not.toBe(card);
        expect(
            screen.getByRole('link', { name: 'Ask about this project' }),
        ).toBeTruthy();
    });
});
