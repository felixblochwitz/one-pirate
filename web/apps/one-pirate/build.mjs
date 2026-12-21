// vite build never exits on some setups after finishing; exit explicitly
import { build } from 'vite';

await build();
process.exit(0);
