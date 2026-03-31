import LocationHeader from './components/LocationHeader'
import SearchBar from './components/SearchBar'
import CategoryChips from './components/CategoryChips'
import AiBanner from './components/AiBanner'
import PopularAcademies from './components/PopularAcademies'
import RecentReviews from './components/RecentReviews'

export default function HomePage() {
  return (
    <div className="flex w-full flex-col gap-5 pb-6 pt-2">
      <LocationHeader />
      <SearchBar />
      <CategoryChips />
      <AiBanner />
      <PopularAcademies />
      <RecentReviews />
    </div>
  )
}
