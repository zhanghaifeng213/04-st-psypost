interface CategoryHeroProps {
  title: string;
  description: string;
}

export function CategoryHero({ title, description }: CategoryHeroProps) {
  return (
    <div className="jeg_category_hero">
      <div className="container">
        <h1 className="jeg_category_title">{title}</h1>
        <p className="jeg_category_description">{description}</p>
      </div>
    </div>
  );
}
