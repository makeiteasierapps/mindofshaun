import { Badge } from '@/components/ui/badge';
import {
    Card,
    CardContent,
    CardDescription,
    CardFooter,
    CardHeader,
    CardTitle,
} from '@/components/ui/card';

const textLink =
    'inline-flex min-h-11 items-center text-bone underline underline-offset-[3px] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brass';

export function ProjectCard({ project, matched = false, probability = null }) {
    const score = typeof probability === 'number' ? probability.toFixed(2) : '';
    return (
        <Card
            id={project.id}
            tabIndex={-1}
            className="flex h-full flex-col focus:outline-solid focus:outline-2 focus:outline-offset-2 focus:outline-brass"
        >
            <CardHeader>
                {matched ? (
                    <p className="m-0 font-mono text-xs leading-6 tracking-[0.02em] text-quiet tabular-nums">
                        Closest to your idea · {score}
                    </p>
                ) : null}
                <CardTitle>
                    <h3 className="m-0">{project.title}</h3>
                </CardTitle>
                <CardDescription>{project.lede}</CardDescription>
            </CardHeader>
            <CardContent className="flex flex-1 flex-col gap-4">
                {project.image ? (
                    <div className="flex justify-center overflow-hidden rounded-[8px] border border-line bg-panel p-3">
                        <img
                            src={project.image.src}
                            alt={project.image.alt}
                            width={project.image.width}
                            height={project.image.height}
                            loading="lazy"
                            decoding="async"
                            className="h-auto max-h-56 w-auto max-w-full object-contain"
                        />
                    </div>
                ) : (
                    <div className="flex min-h-28 items-end rounded-[8px] border border-line bg-panel px-4 py-4">
                        <p className="m-0 max-w-none text-[15px] font-semibold text-bone">
                            {project.visual}
                        </p>
                    </div>
                )}
                <p className="mb-0">{project.body}</p>
            </CardContent>
            <CardFooter className="mt-auto flex-col items-start gap-4">
                <ul className="m-0 flex list-none flex-wrap gap-2 p-0">
                    {project.stack.map((tag) => (
                        <li key={tag}>
                            <Badge variant="outline">{tag}</Badge>
                        </li>
                    ))}
                </ul>
                {project.href ? (
                    <a
                        href={project.href}
                        target="_blank"
                        rel="noopener noreferrer"
                        className={textLink}
                    >
                        {project.linkLabel}
                        <span className="sr-only"> (opens in a new tab)</span>
                    </a>
                ) : (
                    <a href="#chat" className={textLink}>
                        Ask about this project
                    </a>
                )}
            </CardFooter>
        </Card>
    );
}
