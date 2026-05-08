import { Link } from 'react-router-dom';
import styles from './Page.module.css';

function Home() {
  return (
    <div className={styles.page}>
      <h1>Welcome</h1>
      <p>
        Browse our collection in the{' '}
        <Link to="/shop" className={styles.link}>
          Shop
        </Link>
        .
      </p>
    </div>
  );
}

export default Home;
