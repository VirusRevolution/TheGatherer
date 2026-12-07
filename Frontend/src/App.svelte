<script>
    import { Router, Route } from 'svelte-tiny-router';
    import Batches from './routes/Batches.svelte';
    import { user, logout } from './lib/user.svelte';
    import Hello from './components/Hello.svelte';
    import Login from './components/Login.svelte';
    import Projects from './routes/Projects.svelte';
    import NavBar from './components/NavBar.svelte';
    import Profile from './components/Profile.svelte';
</script>

<style>
  .logo {
    height: 6em;
    padding: 1.5em;
    will-change: filter;
    transition: filter 300ms;
  }
  .logo:hover {
    filter: drop-shadow(0 0 2em #646cffaa);
  }
  .logo.svelte:hover {
    filter: drop-shadow(0 0 2em #ff3e00aa);
  }
  .read-the-docs {
    color: #888;
  }
</style>

<Router>
{#if !user.name}
<Login />
{:else}
    <NavBar />
<main>
    <Route path="/projects" component={Projects} />
    <Route path="/batches"  component={Batches} />
    <Route path="/profile"  component={Profile} />
    <Route                  component={Hello} />

    <a href="https://github.com/VirusRevolution/TheGatherer">GitHub repository</a>
</main>
{/if}
</Router>

