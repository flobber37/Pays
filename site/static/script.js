countries.forEach(country => {

  country.addEventListener("click", () => {

    if (selectedCountry) {
      selectedCountry.classList.remove("selected");
    }

    // ajouter la sélection au nouveau
    country.classList.add("selected");
    selectedCountry = country;
